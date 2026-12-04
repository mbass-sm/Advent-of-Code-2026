def min_instructions(barcode: str) -> int:
    n = len(barcode)
    for p in range(1, n + 1):
        valid = True
        for r in range(p):
            # Collect all known (non-'?') colors at indices r, r+p, r+2p, ...
            seen = None
            for ch in barcode[r::p]:
                if ch != '?':
                    if seen is None:
                        seen = ch
                    elif ch != seen:
                        valid = False
                        break
            if not valid:
                break
        if valid:
            return p
    return n

def total_instructions(barcodes: list[str]) -> int:
    return sum(min_instructions(b.strip()) for b in barcodes if b.strip())

with open("Day 4.txt", "r") as file:
    barcodes = file.readlines()

print(total_instructions(barcodes))

with open("Day 4.txt", "r") as file:
    barcode = "".join(line.strip() for line in file)

print(min_instructions(barcode))