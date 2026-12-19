/* Sons do site (documento da cliente de 18/12/2026): clique suave nos
   botões e som de acerto/erro ao abrir a resposta do quiz. A escolha
   ligado/desligado (menu "⋯") fica lembrada neste navegador. */
(function () {
    var CHAVE = "gurizadinhaSom";
    var BOTOES = "button, .btn, .obra-navegacao__item, input[type=submit]";
    var clique = new Audio(document.currentScript.dataset.clique);
    clique.preload = "auto";
    clique.volume = 0.5;

    var ligado = true;
    try { ligado = localStorage.getItem(CHAVE) !== "desligado"; } catch (e) {}

    function tocar(som) {
        if (!ligado) { return; }
        som.currentTime = 0;
        var promessa = som.play();
        // O navegador pode bloquear o som automático: segue sem som.
        if (promessa) { promessa.catch(function () {}); }
    }

    function botaoDoEvento(evento) {
        var botao = evento.target.closest && evento.target.closest(BOTOES);
        // Links, menu e "Sair" ficam sem som.
        return botao && !botao.disabled && !botao.closest(".navbar") ? botao : null;
    }

    // Com o mouse o som sai ao apertar, para dar tempo de tocar antes de a
    // página trocar; no toque e no teclado, no próprio clique.
    var jaTocou = null;
    document.addEventListener("pointerdown", function (evento) {
        jaTocou = null;
        if (evento.pointerType !== "mouse" || evento.button !== 0) { return; }
        jaTocou = botaoDoEvento(evento);
        if (jaTocou) { tocar(clique); }
    }, true);
    document.addEventListener("click", function (evento) {
        var botao = botaoDoEvento(evento);
        if (botao && botao !== jaTocou) { tocar(clique); }
        jaTocou = null;
    }, true);

    // Botão do menu.
    var controle = document.querySelector(".navbar__som");
    function mostrarEstado() {
        controle.textContent = ligado ? "Som: ligado" : "Som: desligado";
        controle.setAttribute("aria-pressed", ligado ? "true" : "false");
    }
    if (controle) {
        controle.hidden = false;
        mostrarEstado();
        controle.addEventListener("click", function () {
            ligado = !ligado;
            try { localStorage.setItem(CHAVE, ligado ? "ligado" : "desligado"); } catch (e) {}
            mostrarEstado();
            tocar(clique);
        });
    }

    // Quiz: só quando a página é aberta, não ao recarregar nem ao voltar.
    var abertura = document.querySelector("[data-som-ao-abrir]");
    var navegacao = performance.getEntriesByType("navigation")[0];
    if (abertura && (!navegacao || navegacao.type === "navigate")) {
        tocar(new Audio(abertura.dataset.somAoAbrir));
    }
})();
