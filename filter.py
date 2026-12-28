"""Prepoznavanje uvreda u tekstu (bez ovisnosti o Discordu)."""
import re
import unicodedata

LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s",
                      "7": "t", "@": "a", "$": "s"})


def normalize(text: str) -> str:
    """Mala slova, bez kvačica i nevidljivih znakova."""
    text = unicodedata.normalize("NFKD", text.casefold()).replace("đ", "d")
    return "".join(c for c in text
                   if not unicodedata.combining(c) and unicodedata.category(c) != "Cf")


def pattern(word: str, prefix: bool) -> re.Pattern:
    """Dopušta ponavljanje slova (gluuupi), ali ne i manje slova (ass nije as)."""
    runs = [m.group(0) for m in re.finditer(r"(.)\1*", word)]
    regex = "".join(f"{r[0]}{{{len(r)},}}" for r in runs)
    return re.compile(regex + ("[a-z0-9]*" if prefix else ""))


def tokenize(text: str) -> list[str]:
    tokens = []
    for raw in re.findall(r"[a-z0-9@$]+", normalize(text)):
        # brojke pretvaramo u slova samo ako riječ već sadrži slova
        if re.search(r"[a-z]", raw):
            raw = raw.translate(LEET)
        tokens.append(raw)

    # spoji razmaknuta slova: "g l u p i" ili "g.l.u.p.i" -> "glupi"
    merged, letters = [], []
    for token in tokens + [""]:
        if len(token) == 1:
            letters.append(token)
            continue
        if len(letters) >= 3:
            merged.append("".join(letters))
        else:
            merged.extend(letters)
        letters = []
        if token:
            merged.append(token)
    return merged


class WordFilter:
    def __init__(self, lines):
        self.patterns = []  # svaki uzorak: lista regexa, po jedan za svaku riječ
        for line in lines:
            line = line.split("#", 1)[0].strip()
            parts = []
            for word in line.split():
                prefix = word.endswith("*")
                clean = re.sub(r"[^a-z0-9]", "", normalize(word))
                if clean:
                    parts.append(pattern(clean, prefix))
            if parts:
                self.patterns.append(parts)

    @classmethod
    def from_file(cls, path):
        with open(path, encoding="utf-8") as f:
            return cls(f)

    def find(self, text: str):
        """Vraća pronađenu zabranjenu riječ/izraz ili None."""
        tokens = tokenize(text)
        for parts in self.patterns:
            n = len(parts)
            for i in range(len(tokens) - n + 1):
                window = tokens[i:i + n]
                if all(p.fullmatch(t) for t, p in zip(window, parts)):
                    return " ".join(window)
        return None
