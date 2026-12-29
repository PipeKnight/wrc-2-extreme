"""Find the vector programs in the unpacked game, so that the setup compiles them before the game needs them.

The boot program is packed, so nothing of this can be read from the disc. Once the game has unpacked itself, its vector code lies in memory as the
upload commands (VIF MPG) that it later sends to the vector unit. A program can start at the head of an uploaded module and behind every end, jump
and call: there the game goes on with the next start command, enters through a table of jumps, or comes back from a routine. Some calls are made by
hand: the program puts the number of a place just ahead into a register and branches; the routine comes back to that place. Places that only a branch
of the same program reaches are part of that program. No address is written down here, so other versions of the disc work as well.

From my port of the first WRC (fb749e0); the method is the one of my TOCA Race Driver ports."""
import struct

MEMORY = 16384  # bytes of code memory of vector unit 1
JUMPS = (0x20, 0x21, 0x24, 0x25)  # B, BAL, JR, JALR
IADDIU = 8
AHEAD = 8  # instructions between such a number and its place, at most; three in this game


def upload(program, at):
    """Where the upload command at this offset puts its code, the code's offset and its size; None if there is no such command."""
    if at + 4 > len(program):
        return None
    word, = struct.unpack_from("<I", program, at)
    size, to = (word >> 16 & 255 or 256) * 8, (word & 0xFFFF) * 8
    return (to, at + 4, size) if word >> 24 & 127 == 0x4A and to + size <= MEMORY and at + 4 + size <= len(program) else None


def looks_like_code(code):
    """Data can look like an upload command. In vector code many instruction pairs do nothing in one half."""
    idle = sum(low in (0x8000033C, 0x80000000) or up & 0x7FFFFFF == 0x2FF for low, up in struct.iter_unpack("<II", code))
    return idle > len(code) // 8 * .08


def modules(program):
    """Address in the vector unit and code of every module: upload commands that follow each other without a gap."""
    at = 4  # the code is aligned to 8 bytes, so its command lies 4 bytes before that
    while at < len(program):
        if program[at + 3] & 127 != 0x4A or not (part := upload(program, at)):
            at += 8
            continue
        start, code = part[0], b""
        while part and part[0] == start + len(code):
            code += program[part[1]:part[1] + part[2]]
            at = part[1] + part[2]
            while program[at:at + 4] == bytes(4) and at & 7 != 4:  # a command that does nothing, up to the next aligned place
                at += 4
            part = upload(program, at)
        at += (4 - at) % 8
        if looks_like_code(code):
            yield start, code


def starts(start, code):
    """The places of a module where a program can start."""
    found = {start}
    for i, (low, up) in enumerate(struct.iter_unpack("<II", code)):
        jump = not up >> 31 and low >> 25 in JUMPS  # with bit 31 the lower half is a number
        if (jump or up >> 30 & 1) and (i + 2) * 8 < len(code):  # behind the instruction that still runs
            found.add(start + (i + 2) * 8)
        if not up >> 31 and low >> 25 == IADDIU and not low >> 11 & 31:  # a number into a register: the place where a routine comes back?
            place = ((low >> 21 & 15) << 11 | low & 0x7FF) * 8
            if 0 < place - start - i * 8 <= AHEAD * 8 and place < start + len(code):
                found.add(place)
    return sorted(found)


def images(program):
    """Name and content of a file for each start: the code memory with the module in it, as the runner takes them from PS2_VU_PREPARE.

    A short module that ends exactly where a longer one ends is a variant of its tail: loaded over it, both together are one more module. The game also
    keeps shared routines in a module that ends exactly where the others begin. It stays loaded and each side jumps into the other, so every pair of
    them is one image."""
    found = list(modules(program))
    found += [(start, code[:tail - start] + variant) for start, code in found for tail, variant in found
              if start < tail and start + len(code) == tail + len(variant)]
    for number, (start, code) in enumerate(found):
        below = [other for other in found if other[0] + len(other[1]) == start]
        for pair, (low, shared) in enumerate(below or [(start, b"")]):
            memory = bytearray(MEMORY)
            memory[low:low + len(shared)] = shared
            memory[start:start + len(code)] = code
            for place in sorted({*starts(start, code), *(starts(low, shared) if shared else ())}):
                yield f"{number}_{pair}_{place:04X}.bin", bytes(memory)
