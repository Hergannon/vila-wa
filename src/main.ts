/// <reference types="@workadventure/iframe-api-typings" />

import { bootstrapExtra } from "@workadventure/scripting-api-extra";

// Script do mapa da vila: abre o HUD do idle RPG para cada jogador que entra.
console.info("[idle-rpg] script do mapa carregado");

WA.onInit()
    .then(async () => {
        await WA.ui.website.open({
            // URL relativa ao arquivo do mapa (public/idle-hud.html vai para a raiz no build)
            url: "./idle-hud.html",
            position: { vertical: "bottom", horizontal: "right" },
            // Começa recolhido; o próprio HUD aumenta a altura quando o jogador clica nele
            size: { height: "64px", width: "320px" },
            // Margem inferior para não cobrir a barra de ações do WorkAdventure
            margin: { bottom: "80px", right: "12px" },
            allowApi: true, // obrigatório: o HUD salva o progresso em WA.player.state
        });

        // Recursos extras do kit (portas, sinos, propriedades avançadas do Tiled)
        bootstrapExtra().catch((e) => console.error(e));
    })
    .catch((e) => console.error("[idle-rpg] falha ao abrir o HUD", e));

export {};
