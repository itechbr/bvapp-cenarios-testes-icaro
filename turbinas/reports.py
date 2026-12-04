"""Geração de conteúdo CSV e PDF do módulo de turbinas."""

import csv
import io


CSV_FIELDS = (
    "numero_serie", "potencia_nominal", "modelo", "fabricante", "fornecedor",
    "usina", "inversor", "posse", "status", "garantia_compra",
    "garantia_instalacao", "data_instalacao", "data_operacao",
)
CSV_HEADERS = (
    "Número de Série", "Potência", "Modelo", "Fabricante", "Fornecedor",
    "Usina", "Inversor", "Posse", "Situação", "Garantia de Compra",
    "Garantia de Instalação", "Data de Instalação", "Data de Entrada em Operação",
)


def csv_filtrado(turbinas):
    """Retorna CSV separado por ponto e vírgula com as 13 colunas oficiais."""
    output = io.StringIO()
    writer = csv.writer(output, delimiter=";")
    writer.writerow(CSV_HEADERS)
    writer.writerows([[t.get(chave, "") for chave in CSV_FIELDS] for t in turbinas])
    return output.getvalue()


def pdf(linhas, titulo="BVapp - Relatorio de Turbinas Eolicas"):
    """Gera um PDF 1.4 de uma página sem dependência externa."""
    texto = [titulo, "-" * 70, *linhas]
    comandos = ["BT", "/F1 8 Tf", "40 800 Td", "12 TL"]
    for linha in texto:
        valor = str(linha).encode("latin-1", errors="replace").decode("latin-1")
        valor = valor.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        comandos.append(f"({valor}) Tj T*")
    comandos.append("ET")
    content = "\n".join(comandos).encode("latin-1")
    objetos = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [4 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>\nendobj\n",
        b"4 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R >> >> /Contents 5 0 R >>\nendobj\n",
        f"5 0 obj\n<< /Length {len(content)} >>\nstream\n".encode() + content + b"\nendstream\nendobj\n",
    ]
    resultado = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for objeto in objetos:
        offsets.append(len(resultado))
        resultado.extend(objeto)
    xref = len(resultado)
    resultado.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        resultado.extend(f"{offset:010d} 00000 n \n".encode())
    resultado.extend(f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    return bytes(resultado)


def pdf_coletivo(turbinas, filtros):
    linhas = [f"Total de registros: {len(turbinas)}", f"Filtros: {filtros}"]
    linhas.extend(
        f"{t['numero_serie']} | {t['potencia_nominal']} | {t['modelo']} | {t['fabricante']} | {t['usina']} | {t['status']}"
        for t in turbinas
    )
    return pdf(linhas)


def pdf_individual(turbina):
    serie = turbina["numero_serie"]
    linhas = [
        f"FICHA TECNICA INDIVIDUAL - ATIVO: {serie}", f"Numero de Serie: {serie}",
        f"Usina / Parque Eolico: {turbina.get('usina', '')}",
        f"Inversor Associado: {turbina.get('inversor', '')}",
        f"Modelo: {turbina.get('modelo', '')}", f"Potencia Nominal: {turbina.get('potencia_nominal', '')} W",
        f"Rotor: {turbina.get('rotor', '')}", f"Torre: {turbina.get('torre', '')}",
        f"Fabricante: {turbina.get('fabricante', '')}", f"Fornecedor: {turbina.get('fornecedor', '')}",
        f"Garantia de Compra: {turbina.get('garantia_compra', '')} meses",
    ]
    if turbina.get("has_historico") or turbina.get("historico_operacional"):
        linhas += ["HISTORICO OPERACIONAL", *turbina.get("historico_operacional", []), "COOPERATIVA", *turbina.get("cooperados", [])]
    return pdf(linhas, f"BVapp - Ficha Tecnica Individual ({serie})")
