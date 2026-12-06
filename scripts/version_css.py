"""Post-render: pone un hash al nombre de styles.css (styles.<hash>.css).

GitHub Pages deja que el navegador guarde los archivos 10 minutos. Si el CSS cambia
pero conserva el nombre, los visitantes siguen viendo el diseño viejo. Con el hash en
el nombre, cada cambio de diseño genera una dirección nueva y se ve al instante.
"""
import hashlib
import os
import re
import sys

out = os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "docs")
css = os.path.join(out, "styles.css")
if not os.path.exists(css):
    sys.exit(0)

with open(css, "rb") as f:
    digest = hashlib.sha256(f.read()).hexdigest()[:8]
new_name = f"styles.{digest}.css"

# borra versiones anteriores y renombra la actual
for name in os.listdir(out):
    if re.fullmatch(r"styles\.[0-9a-f]{8}\.css", name):
        os.remove(os.path.join(out, name))
os.rename(css, os.path.join(out, new_name))

# actualiza las referencias en todas las páginas
for root, _, files in os.walk(out):
    for name in files:
        if not name.endswith(".html"):
            continue
        path = os.path.join(root, name)
        with open(path, encoding="utf-8") as f:
            html = f.read()
        updated = html.replace('styles.css"', f'{new_name}"')
        if updated != html:
            with open(path, "w", encoding="utf-8") as f:
                f.write(updated)

print(f"CSS versionado: {new_name}")
