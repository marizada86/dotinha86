import { useState } from "react";
import { Zoom } from "./PollCard.jsx";

// Imagem de um post do Mural, com ampliação (a mesma janela das votações).
export default function PostPicture({ image, title }) {
  const [zoom, setZoom] = useState(false);
  return (
    <>
      <button type="button" className="post-picture" aria-label={`Ampliar a imagem de "${title}": ${image.alt}`}
        onClick={() => setZoom(true)}>
        <img src={image.url} alt={image.alt} loading="lazy" decoding="async" />
      </button>
      {zoom && <Zoom option={{ image: image.url, alt: image.alt, label: title }} onClose={() => setZoom(false)} />}
    </>
  );
}
