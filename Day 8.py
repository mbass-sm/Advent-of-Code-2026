import math

#def find_password(seed: str, start: int, length: int) -> str:
#    chars = list(seed.strip())
#    target_len = start - 1 + length
#    n = 1
#
#    while len(chars) < target_len:
#        # 1-indexed Nth letter is at index n - 1; take n letters and reverse
#        chars.extend(chars[n - 1 : 2 * n - 1][::-1])
#        n += 1
#
#    return "".join(chars[start - 1 : target_len])

def find_password(seed: str, start: int, length: int) -> str:
    seed = seed.strip()
    return "".join(char_at(seed, i) for i in range(start - 1, start - 1 + length))

def char_at(seed: str, idx: int) -> str:
    seed_len = len(seed)

    while idx >= seed_len:
        d = idx - seed_len
        # Find the step n that created this index: n*(n-1)//2 <= d < n*(n+1)//2
        n = (1 + math.isqrt(1 + 8 * d)) // 2
        # Offset k (0 <= k < n) inside the block appended at step n
        k = d - (n * (n - 1)) // 2
        # Step n appended chars[n-1 : 2*n-1] in reverse, so offset k came from (2*n - 2) - k
        idx = (2 * n - 2) - k

    return seed[idx]

seed = "abcde"
password_start = 60
password_length = 8

print(find_password(seed, password_start, password_length))

seed = "snfmqphd"
password_start = 1679
password_length = 16

print(find_password(seed, password_start, password_length))


seed = "abcde"
password_start = 100000000000060
password_length = 8

print(find_password(seed, password_start, password_length)) #Should be edebcaac

seed = "snfmqphd"
password_start = 1679 + 100000000000000
password_length = 16

print(find_password(seed, password_start, password_length))