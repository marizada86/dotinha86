import { fitSize, shrinkSteps } from "./community.js";

// Reduz a imagem no navegador antes de enviar (PLAN-DOTA86-071), para caber no limite do servidor. O servidor valida e
// regrava de novo: isto não é uma proteção, é só para a foto do celular ou a captura de tela passar.
export const ACCEPT = ["image/png", "image/jpeg", "image/webp"];
const MAX_SOURCE = 15 * 1024 * 1024;

const encode = (canvas, type, quality) => new Promise((resolve) => canvas.toBlob(resolve, type, quality));

export async function shrinkImage(file, { side, upload }) {
  if (!ACCEPT.includes(file.type)) throw new Error("Envie uma imagem PNG, JPEG ou WebP.");
  if (file.size > MAX_SOURCE) throw new Error("A imagem passa de 15 MB. Escolha uma menor.");
  let bitmap;
  try { bitmap = await createImageBitmap(file, { imageOrientation: "from-image" }); } catch {
    throw new Error("Não deu para ler esta imagem.");
  }
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  try {
    for (const step of shrinkSteps(side)) {
      const { width, height } = fitSize(bitmap.width, bitmap.height, step.side);
      canvas.width = width;
      canvas.height = height;
      ctx.drawImage(bitmap, 0, 0, width, height);
      let blob = await encode(canvas, "image/webp", step.quality);
      if (blob?.type !== "image/webp") {            // navegador sem WebP: JPEG, com fundo no lugar da transparência
        ctx.globalCompositeOperation = "destination-over";
        ctx.fillStyle = "#000";
        ctx.fillRect(0, 0, width, height);
        ctx.globalCompositeOperation = "source-over";
        blob = await encode(canvas, "image/jpeg", step.quality);
      }
      if (blob && blob.size <= upload) return new File([blob], "mural", { type: blob.type });
    }
  } finally {
    bitmap.close();
  }
  throw new Error("Não deu para reduzir esta imagem o bastante. Escolha outra.");
}
