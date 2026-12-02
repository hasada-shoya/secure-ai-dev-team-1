def make_multiplication_table(size: int = 9) -> str:
    """1 から size までの掛け算表を作成して返す。"""
    width = len(str(size * size))
    rows = []

    for i in range(1, size + 1):
        row = " ".join(f"{i * j:{width}d}" for j in range(1, size + 1))
        rows.append(row)

    return "\n".join(rows)


if __name__ == "__main__":
    print(make_multiplication_table())
