import { FRAGMENT_SHADER, VERTEX_SHADER } from "./shader";

type Rgb = [number, number, number];

const toRgb = (hex: string) => [1, 3, 5].map((start) => parseInt(hex.slice(start, start + 2), 16) / 255) as Rgb;
const approach = <T extends number[]>(current: T, target: T, step: number) =>
  current.map((value, index) => value + (target[index]! - value) * step) as T;

function createProgram(gl: WebGLRenderingContext): WebGLProgram | null {
  const program = gl.createProgram();
  for (const [type, source] of [
    [gl.VERTEX_SHADER, VERTEX_SHADER],
    [gl.FRAGMENT_SHADER, FRAGMENT_SHADER],
  ] as const) {
    const shader = gl.createShader(type)!;
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  return gl.getProgramParameter(program, gl.LINK_STATUS) ? program : null;
}

/** Anima la seda en el lienzo. Devuelve null si el navegador no puede dibujarla. */
export function createSilk(canvas: HTMLCanvasElement, hex: string) {
  const gl = canvas.getContext("webgl");
  const program = gl && createProgram(gl);
  if (!gl || !program) return null;

  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  // Un solo triángulo que cubre todo el lienzo.
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const uniform = (name: string) => gl.getUniformLocation(program, name);
  const uniforms = {
    resolution: uniform("resolution"),
    pointer: uniform("pointer"),
    time: uniform("time"),
    color: uniform("color"),
  };

  const still = matchMedia("(prefers-reduced-motion: reduce)");
  let color = toRgb(hex);
  let targetColor = color;
  let pointer: [number, number] = [0.35, 0];
  let targetPointer = pointer;
  let frame = 0;
  let visible = true;

  const draw = (milliseconds: number) => {
    const scale = Math.min(devicePixelRatio, 1.5);
    const width = Math.round(canvas.clientWidth * scale);
    const height = Math.round(canvas.clientHeight * scale);
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
      gl.viewport(0, 0, width, height);
    }
    color = approach(color, targetColor, still.matches ? 1 : 0.05);
    pointer = still.matches ? pointer : approach(pointer, targetPointer, 0.04);
    gl.uniform2f(uniforms.resolution, width, height);
    gl.uniform2f(uniforms.pointer, ...pointer);
    gl.uniform1f(uniforms.time, still.matches ? 8 : milliseconds / 1000);
    gl.uniform3f(uniforms.color, ...color);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (visible) frame = requestAnimationFrame(draw);
  };

  const redraw = () => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(draw);
  };

  const follow = (event: PointerEvent) => {
    const box = canvas.getBoundingClientRect();
    targetPointer = [
      ((event.clientX - box.left - box.width / 2) / box.height) * 1.5,
      (0.5 - (event.clientY - box.top) / box.height) * 1.5,
    ];
  };

  // Fuera de pantalla no se dibuja.
  const observer = new IntersectionObserver(([entry]) => {
    visible = entry!.isIntersecting;
    if (visible) redraw();
  });
  observer.observe(canvas);
  addEventListener("pointermove", follow);
  redraw();

  return {
    setColor(next: string) {
      targetColor = toRgb(next);
      redraw();
    },
    destroy() {
      cancelAnimationFrame(frame);
      observer.disconnect();
      removeEventListener("pointermove", follow);
    },
  };
}
