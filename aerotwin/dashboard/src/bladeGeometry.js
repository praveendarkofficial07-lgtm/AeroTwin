import * as THREE from "three";
import { applyVertexColors } from "./colorMap.js";

export const SPAN = 4;
export const NU = 80; // points around the airfoil
export const NV = 50; // points along the span

// NACA 0012 half-thickness at chord position x in [0, 1]
export function thickness(x) {
    return (
        0.6 *
        (0.2969 * Math.sqrt(x) -
            0.126 * x -
            0.3516 * x ** 2 +
            0.2843 * x ** 3 -
            0.1015 * x ** 4)
    );
}

// placeholder temperature in [0, 1]; the PINN prediction replaces this later
export function fakeTemperature(xc, s) {
    return Math.min(1, Math.max(0, 0.9 * (1 - s) * (1 - 0.6 * xc) + 0.1));
}

// Build a tapered, twisted blade mesh with per-vertex temperature colours.
export function buildBladeGeometry(temperatureFn = fakeTemperature) {
    const positions = [];
    const values = [];
    const indices = [];

    for (let j = 0; j <= NV; j++) {
        const s = j / NV;
        const chord = 1.2 - 0.5 * s; // taper
        const twist = 0.7 * s; // radians
        for (let i = 0; i < NU; i++) {
            const phi = (i / NU) * 2 * Math.PI;
            const xc = 0.5 * (1 + Math.cos(phi));
            const side = Math.sin(phi) >= 0 ? 1 : -1;
            const px = (xc - 0.3) * chord;
            const py = side * thickness(xc) * chord;
            const x = px * Math.cos(twist) - py * Math.sin(twist);
            const y = px * Math.sin(twist) + py * Math.cos(twist);
            positions.push(x, s * SPAN - SPAN / 2, y);
            values.push(temperatureFn(xc, s));
        }
    }

    for (let j = 0; j < NV; j++) {
        for (let i = 0; i < NU; i++) {
            const a = j * NU + i;
            const b = j * NU + ((i + 1) % NU);
            const c = (j + 1) * NU + i;
            const d = (j + 1) * NU + ((i + 1) % NU);
            indices.push(a, c, b, b, c, d);
        }
    }

    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    applyVertexColors(g, values);
    g.setIndex(indices);
    g.computeVertexNormals();
    return g;
}
