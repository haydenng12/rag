"""Draw synthetic, reproducible invoice pages without external files or fonts."""
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject, NumberObject

HEADERS = ("Description", "Quantity", "Unit price", "Amount")
ITEMS = (
    ("Support", "2", "150.00", "300.00"),
    ("Travel credit", "", "", "-15.00"),
    ("Cloud\nbackup", "1", "27.50", "27.50"),
)
SECOND = (
    ("Equipment", "3", "1,200.00", "3,600.00"),
    ("Freight", "1", "0.00", "0.00"),
)


def text(x, y, value):
    return f"BT /F1 10 Tf {x} {y} Td ({value}) Tj ET"


def grid(rows, top=670, headers=HEADERS):
    columns = (40, 248, 332, 436, 560)
    bottom = top - 36 * (len(rows) + 1)
    commands = [f"{x} {top} m {x} {bottom} l S" for x in columns]
    for i, row in enumerate((headers, *rows)):
        y = top - 36 * i
        commands.append(f"40 {y} m 560 {y} l S")
        for left, value in zip(columns[:-1], row, strict=True):
            for offset, line in enumerate(value.splitlines()):
                commands.append(text(left + 5, y - 14 - 12 * offset, line))
    return "\n".join(commands + [f"40 {bottom} m 560 {bottom} l S"])


def write_pdf(path, pages):
    """Each page specifies drawing commands and the side length of a raster."""
    writer = PdfWriter()
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                             NameObject("/Subtype"): NameObject("/Type1"),
                             NameObject("/BaseFont"): NameObject("/Helvetica")})
    for drawing, size in pages:
        page = writer.add_blank_page(width=612, height=792)
        resources = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
        if size:
            image = DecodedStreamObject()
            image.update({NameObject("/Type"): NameObject("/XObject"),
                          NameObject("/Subtype"): NameObject("/Image"),
                          NameObject("/Width"): NumberObject(2),
                          NameObject("/Height"): NumberObject(2),
                          NameObject("/ColorSpace"): NameObject("/DeviceGray"),
                          NameObject("/BitsPerComponent"): NumberObject(8)})
            image.set_data(bytes([0, 255, 255, 0]))
            resources[NameObject("/XObject")] = DictionaryObject({NameObject("/Im"): writer._add_object(image)})
            drawing += f"\nq {size} 0 0 {size} 10 10 cm /Im Do Q"
        page[NameObject("/Resources")] = resources
        stream = DecodedStreamObject()
        stream.set_data(drawing.encode("ascii"))
        page[NameObject("/Contents")] = writer._add_object(stream)
    writer.write(path)


def invoice(path):
    pages = []
    for number, rows in enumerate((ITEMS, SECOND), 1):
        body = [text(40, 750, f"Invoice Number: LAB-{number}"), text(40, 730, "Vendor: Birch"),
                text(40, 710, "Currency: USD"), grid(rows), text(40, 380, "Payment terms: Net 30")]
        pages.append(("\n".join(body), 0))
    write_pdf(path, pages)
