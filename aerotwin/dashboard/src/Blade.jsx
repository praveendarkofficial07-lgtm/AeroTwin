import { useMemo } from "react";
import * as THREE from "three";

const SPAN = 4;
const NU = 80; // points around the airfoil
const NV = 50; // points along the span

// airfoil half-thickness (NACA 0012) at chord position x in [0, 1]
function thickness(x) {
    return (
        0.6 *
        (0.2969 * Math.sqrt(x) - 0.126 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
    );
}

// placeholder temperature in [0, 1]; the PINN prediction replaces this later
function fakeTemperature(xc, s) {
    return Math.min(1, Math.max(0, 0.9 * (1 - s) * (1 - 0.6 * xc) + 0.1));
}

// simple blue -> cyan -> yellow -> red colormap
function heat(t) {
    const c = new THREE.Color();
    if (t < 0.33) c.setRGB(0, t * 3, 1);
    else if (t < 0.66) c.setRGB((t - 0.33) * 3, 1, 1 - (t - 0.33) * 3);
    else c.setRGB(1, 1 - (t - 0.66) * 3, 0);
    return c;
}

export default function Blade() {
    const geometry = useMemo(() => {
        const positions = [];
        const colors = [];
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
                positions.push(x, s * SPAN - SPAN / 2, y); // blade axis points up
                const c = heat(fakeTemperature(xc, s));
                colors.push(c.r, c.g, c.b);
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
        g.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
        g.setIndex(indices);
        g.computeVertexNormals();
        return g;
    }, []);

    return (
        <mesh geometry={geometry}>
            <meshStandardMaterial vertexColors side={THREE.DoubleSide} roughness={0.5} />
        </mesh>
    );
}