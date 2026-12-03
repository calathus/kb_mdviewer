"use strict";

window.MathJax = {
  loader: {load: ["ui/safe"]},
  tex: {
    packages: ["base", "ams", "noundefined"],
    maxMacros: 500,
    maxBuffer: 4096,
  },
  options: {
    enableMenu: false,
    safeOptions: {
      allow: {URLs: "none", classes: "none", cssIDs: "none", styles: "none"},
    },
  },
  startup: {
    typeset: false,
    async pageReady() {
      await MathJax.startup.defaultPageReady();
      const formulas = document.querySelectorAll("#markdown-document .math");
      for (const element of Array.from(formulas).slice(0, 256)) {
        const source = element.textContent.trim();
        if (source.length > 2048) continue;
        const display = element.classList.contains("block");
        try {
          const metrics = MathJax.getMetricsFor(element, display);
          const output = await MathJax.tex2chtmlPromise(source, {...metrics, display});
          if (!output.querySelector("mjx-merror")) element.replaceChildren(output);
        } catch {
          // Keep the escaped source visible when MathJax cannot render it.
        }
      }
      document.head.append(MathJax.chtmlStylesheet());
    },
  },
};
