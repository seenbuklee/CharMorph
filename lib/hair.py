# ##### BEGIN GPL LICENSE BLOCK #####
#
#  This program is free software; you can redistribute it and/or
#  modify it under the terms of the GNU General Public License
#  as published by the Free Software Foundation; either version 3
#  of the License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software Foundation,
#  Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301, USA.
#
# ##### END GPL LICENSE BLOCK #####
#
# Copyright (C) 2021-2022 Michael Vigovsky
import random
import numpy

import bpy  # pylint: disable=import-error

from . import fit_calc, utils
from ..global_logger import logger

curve_fit_max_anchors = 4
curve_fit_smoothing_steps = 2


def np_particles_data(obj, particles, precision=numpy.float32):
    cnt = numpy.empty(len(particles), dtype=numpy.int32)
    total = 0
    mx = 1
    for i, p in enumerate(particles):
        c = len(p.hair_keys) - 1
        cnt[i] = c
        total += c
        if c > mx:
            mx = c

    data = numpy.empty((total, 3), dtype=precision)
    tmp = numpy.empty(mx * 3 + 3, dtype=precision)
    i = 0
    for p in particles:
        t2 = tmp[:len(p.hair_keys) * 3]
        p.hair_keys.foreach_get("co_local", t2)
        t2 = t2[3:].reshape((-1, 3))
        data[i:i + len(t2)] = t2
        i += len(t2)

    utils.np_matrix_transform(data, obj.matrix_world.inverted())
    return {"cnt": cnt, "data": data}


def export_hair(obj, psys_idx, filepath, precision):
    pss = obj.particle_systems
    old_psys_idx = pss.active_index
    pss.active_index = psys_idx

    psys = pss[psys_idx]
    is_global = psys.is_global_hair
    with bpy.context.temp_override(object=obj):
        if not is_global:
            bpy.ops.particle.disconnect_hair()
        numpy.savez_compressed(filepath, **np_particles_data(obj, psys.particles, precision))
        if not is_global:
            bpy.ops.particle.connect_hair()

    pss.active_index = old_psys_idx


def update_hair(obj, cnts, morphed):
    t = utils.Timer()
    utils.np_matrix_transform(morphed[1:], obj.matrix_world)
    psys = obj.particle_systems.active
    have_mismatch = False
    t.time("hcalc")

    # I wish I could just get a transformation matrix for every particle and avoid these disconnects/connects!
    with bpy.context.temp_override(object=obj):
        bpy.ops.particle.disconnect_hair()
    t.time("disconnect")
    try:
        pos = 0
        for p, cnt in zip(psys.particles, cnts):
            cnt = int(cnt)
            if len(p.hair_keys) != cnt + 1:
                if not have_mismatch:
                    logger.error("Particle mismatch %d %d", len(p.hair_keys), cnt)
                    have_mismatch = True
                continue
            if pos + cnt + 1 > len(morphed):
                logger.error("Hair data size mismatch: %d + %d > %d", pos, cnt + 1, len(morphed))
                break
            marr = morphed[pos:pos + cnt + 1]
            marr[0] = p.hair_keys[0].co_local
            pos += cnt
            p.hair_keys.foreach_set("co_local", marr.reshape(-1))
    finally:
        t.time("hair_set")
        with bpy.context.temp_override(object=obj):
            bpy.ops.particle.connect_hair()
        t.time("connect")
    return True


class HairData:
    __slots__ = "cnts", "data", "binding"
    cnts: numpy.ndarray
    data: numpy.ndarray
    binding: fit_calc.FitBinding

    def get_morphed(self, diff: numpy.ndarray):
        result = numpy.empty((len(self.data) + 1, 3))
        result[1:] = self.binding.fit(diff)
        result[1:] += self.data
        return result


class HairFitter(fit_calc.MorpherFitCalculator):
    def __init__(self, *args):
        super().__init__(*args)
        self.hair_cache = {}
        self.curve_cache = {}

    def get_diff_arr(self):
        return self.mcore.get_diff()

    def get_hair_data(self, psys):
        if not psys.is_edited:
            return None
        fit_id = psys.settings.get("charmorph_fit_id")
        if fit_id:
            data = self.hair_cache.get(fit_id)
            if isinstance(data, HairData):
                return data

        style = psys.settings.get("charmorph_hairstyle")
        if not style:
            # Not a CharMorph hairstyle (e.g. built-in eyelashes/eyebrows or default hair)
            return None

        z = self.mcore.char.get_np(f"hairstyles/{style}.npz")
        if z is None:
            logger.error("Hairstyle npz file is not found")
            return None

        hd = HairData()
        # Numpy 2 (Blender 5.x) preserves uint8 in pos += cnt, wrapping at 256.
        # Convert to a wide signed int so offsets don't overflow.
        hd.cnts = z["cnt"].astype(numpy.int64)
        hd.data = z["data"].astype(dtype=numpy.float64, casting="same_kind")

        if len(hd.cnts) != len(psys.particles):
            logger.error("Mismatch between current hairsyle and .npz!")
            return None

        hd.binding = self.calc_binding_hair(hd.data)
        self.hair_cache[fit_id] = hd
        return hd

    # use separate get_diff function to support hair fitting for posed characters
    def get_diff_hair(self):
        char = self.mcore.obj
        if not char.find_armature():
            return self.get_diff_arr()

        restore_modifiers = utils.disable_modifiers(char)
        echar = char.evaluated_get(bpy.context.evaluated_depsgraph_get())
        try:
            deformed = echar.to_mesh()
            basis = self.mcore.get_basis_alt_topo()
            if len(deformed.vertices) != len(basis):
                logger.error("Can't fit posed hair: vertex count mismatch")
                return self.get_diff_arr()
            result = numpy.empty(len(basis) * 3)
            deformed.vertices.foreach_get("co", result)
            result = result.reshape(-1, 3)
            result -= basis
            return result
        finally:
            echar.to_mesh_clear()
            for m in restore_modifiers:
                m.show_viewport = True

    def fit_hair(self, obj, idx):
        t = utils.Timer()
        psys = obj.particle_systems[idx]
        hd = self.get_hair_data(psys)
        if not hd:
            return False

        obj.particle_systems.active_index = idx

        restore_modifiers = utils.disable_modifiers(obj, lambda m: m.type == "SHRINKWRAP")
        try:
            update_hair(obj, hd.cnts, hd.get_morphed(self.get_diff_hair()))
        finally:
            for m in restore_modifiers:
                m.show_viewport = True

        t.time("hair_fit")
        return True

    def fit_curves(self, obj, initialize=False):
        curves = obj.data
        point_count = len(curves.points)
        if not point_count:
            logger.error("Curve hairstyle has no control points")
            return False

        basis_name = "charmorph_basis"
        basis_attr = curves.attributes.get(basis_name)
        fit_id = curves.get("charmorph_fit_id")

        if initialize:
            if basis_attr:
                curves.attributes.remove(basis_attr)
            basis = numpy.empty(point_count * 3)
            curves.points.foreach_get("position", basis)
            basis_attr = curves.attributes.new(basis_name, "FLOAT_VECTOR", "POINT")
            basis_attr.data.foreach_set("vector", basis)
            fit_id = f"{random.getrandbits(64):016x}"
            curves["charmorph_fit_id"] = fit_id
        elif not fit_id or not basis_attr:
            return False
        elif basis_attr.domain != "POINT" or basis_attr.data_type != "FLOAT_VECTOR":
            logger.error("Curve hairstyle fitting data has an invalid basis attribute")
            return False

        basis = numpy.empty(point_count * 3)
        basis_attr.data.foreach_get("vector", basis)
        basis = basis.reshape(-1, 3)
        utils.np_matrix_transform(
            basis,
            self.mcore.obj.matrix_world.inverted_safe() @ obj.matrix_world)

        anchor_indices = []
        curve_segments = []
        topology = []
        anchor_start = 0
        for curve in curves.curves:
            first = curve.first_point_index
            length = curve.points_length
            topology.append(length)
            if not length:
                continue
            local_anchors = numpy.linspace(
                0, length - 1, min(length, curve_fit_max_anchors), dtype=numpy.intp)
            anchor_indices.extend(first + local_anchors)
            anchor_end = anchor_start + len(local_anchors)
            curve_segments.append((first, length, local_anchors, anchor_start, anchor_end))
            anchor_start = anchor_end

        if not anchor_indices:
            logger.error("Curve hairstyle has no usable strands")
            return False
        anchor_indices = numpy.asarray(anchor_indices, dtype=numpy.intp)

        cached = self.curve_cache.get(fit_id)
        topology = tuple(topology)
        if cached and cached[0] == topology:
            binding = cached[1]
        else:
            logger.debug(
                "Binding curve hair using %d anchors for %d points",
                len(anchor_indices), point_count)
            binding = self.calc_binding_hair(basis[anchor_indices])
            self.curve_cache[fit_id] = (topology, binding)

        anchor_deltas = binding.fit(self.get_diff_hair())
        fitted = basis.copy()
        for first, length, local_anchors, anchor_begin, anchor_end in curve_segments:
            deltas = numpy.empty((length, 3))
            curve_anchor_deltas = anchor_deltas[anchor_begin:anchor_end]
            for left in range(len(local_anchors) - 1):
                start = local_anchors[left]
                end = local_anchors[left + 1]
                factor = numpy.arange(end - start + 1).reshape(-1, 1) / (end - start)
                deltas[start:end + 1] = (
                    curve_anchor_deltas[left] * (1 - factor)
                    + curve_anchor_deltas[left + 1] * factor)

            for _ in range(curve_fit_smoothing_steps):
                smoothed = deltas.copy()
                smoothed[1:-1] = (
                    0.25 * deltas[:-2] + 0.5 * deltas[1:-1] + 0.25 * deltas[2:])
                smoothed[local_anchors] = curve_anchor_deltas
                deltas = smoothed

            fitted[first:first + length] += deltas

        utils.np_matrix_transform(
            fitted,
            obj.matrix_world.inverted_safe() @ self.mcore.obj.matrix_world)
        curves.points.foreach_set("position", fitted.reshape(-1))
        return True

    def fit_obj_hair(self, obj):
        if obj.type == "CURVES":
            return self.fit_curves(obj)
        if obj.type != "MESH":
            return False
        has_fit = False
        for i in range(len(obj.particle_systems)):
            has_fit |= self.fit_hair(obj, i)
        return has_fit
