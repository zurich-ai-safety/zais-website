"""Post-process: normalise link rectangles and flags so every PDF viewer treats them as clickable."""
import sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, NumberObject, ArrayObject, FloatObject

def fix(path):
    r = PdfReader(path); w = PdfWriter(clone_from=r); n = 0
    named = {}
    names = w._root_object.get("/Names")
    if names and "/Dests" in names:
        arr = names["/Dests"].get_object()["/Names"]
        for i in range(0, len(arr), 2):
            named[str(arr[i])] = arr[i + 1].get_object() if hasattr(arr[i + 1], "get_object") else arr[i + 1]
    for page in w.pages:
        for a in page.get("/Annots") or []:
            a = a.get_object()
            if a.get("/Subtype") != "/Link":
                continue
            x1, y1, x2, y2 = (float(v) for v in a["/Rect"])
            x1, x2, y1, y2 = min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)
            if y2 - y1 < 6:  # superscript citations have line-height 0, so a flat box: give them a real target
                x1, x2, y1, y2 = x1 - 1.5, x2 + 1.5, y1 - 1.5, y1 + 8.5
            a[NameObject("/Rect")] = ArrayObject([FloatObject(x1), FloatObject(y1), FloatObject(x2), FloatObject(y2)])
            # Named destination -> explicit page jump (some viewers ignore named ones)
            d = a.get("/Dest")
            if isinstance(d, str) and d in named:
                a[NameObject("/Dest")] = named[d]
            a[NameObject("/F")] = NumberObject(4)
            a[NameObject("/Border")] = ArrayObject([NumberObject(0)] * 3)
            n += 1
    w.write(path)
    return n

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p, fix(p), "links")
