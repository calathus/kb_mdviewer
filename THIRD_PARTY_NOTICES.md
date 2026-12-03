# Third-party notices

## Bundled browser assets

MathJax 3.2.2 JavaScript, including `tex-chtml.js` and `ui/safe.js`, is redistributed under Apache-2.0. The CommonHTML WOFF assets come from the same distribution. The embedded TeX font notices identify SIL OFL 1.1 and retain the original Design Science and MathJax Consortium credits and reserved names. The vector fonts retain their embedded 2017 MathJax Consortium copyright. The vendor directory preserves upstream assets and both license texts. [MathJax npm distribution](https://registry.npmjs.org/mathjax/-/mathjax-3.2.2.tgz) · [Apache license](src/kb_mdviewer/static/vendor/mathjax/LICENSE) · [Font license](src/kb_mdviewer/static/vendor/mathjax/OFL.txt)

Upstream npm archive SHA-256 `1b9c0a1c44df864e915690558e72adb9cc5203360daefd385084ced3b6c64c09`.

## Installed Python dependencies

The pinned distributions are obtained from PyPI. They are installed separately from the viewer and carry their upstream terms in their distribution metadata or license files. [Dependency pins](requirements-dev.txt) · [PyPI](https://pypi.org/)

| Distribution | Version | License |
|---|---|---|
| Flask | 3.1.3 | BSD-3-Clause |
| blinker | 1.9.0 | MIT |
| click | 8.5.1 | BSD-3-Clause |
| itsdangerous | 2.2.0 | BSD-3-Clause |
| Jinja2 | 3.1.6 | BSD-3-Clause |
| MarkupSafe | 3.0.4 | BSD-3-Clause |
| Werkzeug | 3.1.9 | BSD-3-Clause |
| markdown-it-py | 4.3.0 | MIT, including the distributed markdown-it notice |
| mdit-py-plugins | 0.7.0 | MIT |
| mdurl | 0.1.2 | MIT |
| setuptools | 84.2.1 | MIT |
| wheel | 0.48.0 | MIT |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause |
| pytest | 9.2.0 | MIT |
| iniconfig | 2.3.1 | MIT |
| pluggy | 1.7.0 | MIT |
| Pygments | 2.21.0 | BSD-2-Clause |
| colorama (Windows) | 0.4.6 | BSD-3-Clause |
| exceptiongroup (Python 3.10) | 1.3.2 | MIT |
| tomli (Python 3.10) | 2.5.0 | MIT |
| typing-extensions (Python 3.10) | 4.16.0 | PSF-2.0 |
| Playwright | 1.65.3 | Apache-2.0 |
| greenlet | 3.5.6 | MIT AND PSF-2.0 |

## Downloaded test tools

Playwright provisions Chromium headless shell 159.0.8154.6 (build 1255, Chromium BSD-style license with component notices in `LICENSE.headless_shell`) and FFmpeg build 1013 (`COPYING.LGPLv2.1`). They are used for development verification and are installed into `.venv` by Playwright. The viewer wheel contains the web assets and their licenses. [Playwright browser provisioning](https://playwright.dev/python/docs/browsers)
