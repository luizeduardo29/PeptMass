#!/usr/bin/env python3
"""
fetch_thermo.py
===============
Poe o ThermoRawFileParser oficial ao lado do PeptMass.exe, no pacote do Windows.

    python packaging/fetch_thermo.py dist/PeptMass

Baixa a versao fixada em peptmass.infra.raw_reader (VERSION, URL) do
repositorio oficial (github.com/compomics/ThermoRawFileParser), confere o
SHA-256 e extrai em dist/PeptMass/ThermoRawFileParser.

O conversor vai como programa separado: o PeptMass so o chama por linha de
comando para gerar o mzML. Ele so e usado depois que o usuario aceita a
licenca da Thermo (THERMO_LICENSE, que vai na mesma pasta), na primeira
abertura do programa.
"""

import hashlib
import io
import os
import shutil
import sys
import urllib.request
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from peptmass.infra.raw_reader import SHA256, URL, VERSION  # noqa: E402


def main():
    if len(sys.argv) != 2:
        sys.exit("uso: python packaging/fetch_thermo.py <pasta do pacote, ex.: dist/PeptMass>")
    package = sys.argv[1]
    if not os.path.exists(os.path.join(package, "PeptMass.exe")):
        sys.exit(f"PeptMass.exe nao encontrado em {package}")
    print(f"==> Baixando ThermoRawFileParser {VERSION}...")
    req = urllib.request.Request(URL, headers={"User-Agent": "PeptMass-build"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        sys.exit(f"SHA-256 nao confere: {digest} (esperado {SHA256})")
    target = os.path.join(package, "ThermoRawFileParser")
    shutil.rmtree(target, ignore_errors=True)
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        root = os.path.realpath(target)
        for info in zf.infolist():
            dest = os.path.realpath(os.path.join(target, info.filename))
            if not dest.startswith(root + os.sep):
                sys.exit(f"caminho invalido no zip: {info.filename}")
        zf.extractall(target)
    for name in ("ThermoRawFileParser.exe", "THERMO_LICENSE"):
        if not os.path.exists(os.path.join(target, name)):
            sys.exit(f"{name} ausente no pacote baixado")
    print(f"==> ThermoRawFileParser {VERSION} em {target} (SHA-256 conferido)")


if __name__ == "__main__":
    main()
