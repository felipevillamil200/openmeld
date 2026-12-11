import type { DetailedHTMLProps, HTMLAttributes } from "react";

// Tipos mínimos para usar <model-viewer> (google/model-viewer) dentro de JSX.
declare module "react" {
  namespace JSX {
    interface IntrinsicElements {
      "model-viewer": DetailedHTMLProps<HTMLAttributes<HTMLElement>, HTMLElement> & {
        src?: string;
        alt?: string;
        autoplay?: boolean;
        "auto-rotate"?: boolean;
        "camera-controls"?: boolean;
        "disable-zoom"?: boolean;
        "shadow-intensity"?: string;
        exposure?: string;
      };
    }
  }
}
