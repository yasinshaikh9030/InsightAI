import { useEffect, useRef } from 'react';

export default function GradientWaves() {
  const canvasRef = useRef(null);
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return undefined;
    const ctx = canvas.getContext('2d'); let frame; let width = 0; let height = 0;
    const resize = () => { const rect = canvas.getBoundingClientRect(); const dpr = Math.min(devicePixelRatio || 1, 2); width = rect.width; height = rect.height; canvas.width = width * dpr; canvas.height = height * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); };
    const render = time => { ctx.clearRect(0, 0, width, height); for (let wave = 0; wave < 4; wave += 1) { ctx.beginPath(); ctx.moveTo(0, height); for (let x = 0; x <= width; x += 8) { const y = height * (.56 + wave * .095) + Math.sin(x / (105 + wave * 27) + time / (1700 + wave * 250)) * (34 + wave * 12) + Math.sin(x / 52 - time / 2200) * 13; ctx.lineTo(x, y); } ctx.lineTo(width, height); ctx.closePath(); const gradient = ctx.createLinearGradient(0, 0, width, height); gradient.addColorStop(0, `rgba(249, 115, 22, ${.25 - wave * .035})`); gradient.addColorStop(1, `rgba(255, 247, 237, ${.08 + wave * .02})`); ctx.fillStyle = gradient; ctx.fill(); } frame = requestAnimationFrame(render); };
    const observer = new ResizeObserver(resize); observer.observe(canvas); resize(); frame = requestAnimationFrame(render);
    return () => { observer.disconnect(); cancelAnimationFrame(frame); };
  }, []);
  return <canvas className="gradient-waves" ref={canvasRef} aria-hidden="true" />;
}
