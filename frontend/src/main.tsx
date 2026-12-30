import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";

import App from "./App";
import "./styles/tokens.css";
import "./styles/global.css";
import "./styles/textures.css";
import "./styles/talisman.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter basename={import.meta.env.PROD ? import.meta.env.BASE_URL.replace(/\/$/u, "") : undefined}>
      <App />
    </BrowserRouter>
  </StrictMode>,
);
