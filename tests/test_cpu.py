import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from memory import memory
import cpu


class TestCPU(unittest.TestCase):

    def calistir(self, program):
        mem = memory()

        for i, byte in enumerate(program):
            mem.write(i, byte)

        return cpu.run(mem, 0)

    def test_move(self):
        result = self.calistir([
            0x21, 0x05,  # LOAD R1, 05
            0x40, 0x12,  # MOVE R2, R1
            0xC0, 0x00   # HALT
        ])

        self.assertEqual(result[0], "HALT")
        self.assertEqual(result[4][2], 0x05)

    def test_add(self):
        result = self.calistir([
            0x21, 0x05,
            0x22, 0x03,
            0x53, 0x12,
            0xC0, 0x00
        ])

        self.assertEqual(result[4][3], 8)

    def test_or(self):
        result = self.calistir([
            0x21, 0x0F,
            0x22, 0xF0,
            0x73, 0x12,
            0xC0, 0x00
        ])

        self.assertEqual(result[4][3], 0xFF)

    def test_and(self):
        result = self.calistir([
            0x21, 0x0F,
            0x22, 0xF0,
            0x83, 0x12,
            0xC0, 0x00
        ])

        self.assertEqual(result[4][3], 0x00)

    def test_xor(self):
        result = self.calistir([
            0x21, 0x0F,
            0x22, 0xF0,
            0x93, 0x12,
            0xC0, 0x00
        ])

        self.assertEqual(result[4][3], 0xFF)


    def test_rotate(self):
        result = self.calistir([
            0x21, 0x81,
            0xA1, 0x01,
            0xC0, 0x00
        ])
        self.assertEqual(result[4][1], 0xC0)

    def test_jump(self):
        result = self.calistir([
            0x21, 0x00,
            0xB1, 0x08,
            0x22, 0x09,
            0xC0, 0x00,
            0x22, 0x07,
            0xC0, 0x00
        ])
        self.assertEqual(result[4][2], 0x07)

    def test_add_overflow(self):
        result = self.calistir([
            0x21, 0x7F,
            0x22, 0x01,
            0x53, 0x12,
            0xC0, 0x00
        ])
        self.assertEqual(result[4][3], 0x80)
        self.assertIn("OVERFLOW", result[3][2])
        self.assertEqual(result[0], "HALT")

    def test_halt(self):
        result = self.calistir([0xC0, 0x00])
        self.assertEqual(result[0], "HALT")
        self.assertEqual(result[1], 0)

    def test_invalid_instruction(self):
        result = self.calistir([0x00, 0x00])
        self.assertEqual(result[0], "INVALID INSTRUCTION")
        self.assertEqual(len(result[3]), 1)

    def test_float_overflow(self):
        result = self.calistir([
            0x21, 0x7F,
            0x22, 0x7F,
            0x63, 0x12
        ])
        self.assertEqual(result[0], "FLOAT OVERFLOW")

    def test_pc_donus(self):
        mem = memory()

        mem.write(0xFE, 0xC0)
        mem.write(0xFF, 0x00)

        result = cpu.run(mem, 0xFE)

        self.assertEqual(result[0], "HALT")
        self.assertEqual(result[1], 0xFE)

    def test_step_limit(self):
        result = self.calistir([
            0xB0, 0x00
        ])

        self.assertEqual(result[0], "STEP LIMIT REACHED")
        self.assertEqual(result[2], 1000)

    def test_unconditional_jump(self):
        result = self.calistir([
            0xB0, 0x04,
            0x22, 0x09,
            0x22, 0x08,
            0xC0, 0x00
        ])

        self.assertEqual(result[0], "HALT")
        self.assertEqual(result[4][2], 0x08)

    def test_rotate_sifir(self):
        result = self.calistir([
            0x21, 0x81,
            0xA1, 0x00,
            0xC0, 0x00
        ])

        self.assertEqual(result[4][1], 0x81)

    def test_rotate_sekiz(self):
        result = self.calistir([
            0x21, 0x81,
            0xA1, 0x08,
            0xC0, 0x00
        ])

        self.assertEqual(result[4][1], 0x81)

    def test_jump_kosul_saglanmazsa(self):
        result = self.calistir([
            0x21, 0x05,  # R1 = 05
            0xB1, 0x08,  # R1 != R0, atlama yapılmamalı
            0x22, 0x09,  # R2 = 09
            0xC0, 0x00,  # HALT
            0x22, 0x07,
            0xC0, 0x00
        ])

        self.assertEqual(result[0], "HALT")
        self.assertEqual(result[4][2], 0x09)

    def test_trace_kayitlari(self):
        result = self.calistir([
            0x21, 0x05,
            0xC0, 0x00
        ])

        self.assertEqual(len(result[3]), 2)
        self.assertIn("LOAD R1", result[3][0])
        self.assertIn("HALT", result[3][1])

    def test_indirect_load_store(self):
        mem = memory()

        # 20 adresine AB değerini yaz
        mem.write(0x20, 0xAB)

        program = [
            0x21, 0x20,  # R1 = 20
            0xD2, 0x01,  # R2 = memory[R1]
            0x23, 0xCD,  # R3 = CD
            0xE3, 0x01,  # memory[R1] = R3
            0xC0, 0x00   # HALT
        ]

        for i, byte in enumerate(program):
            mem.write(i, byte)

        result = cpu.run(mem, 0)

        self.assertEqual(result[0], "HALT")
        self.assertEqual(result[4][2], 0xAB)
        self.assertEqual(mem.read(0x20), 0xCD)

    def test_halt_any_operand(self):
        mem = memory()
        mem.write(0, 0xC1)
        mem.write(1, 0x23)

        result = cpu.run(mem, 0)

        self.assertEqual(result[0], "HALT")

if __name__ == "__main__":
    unittest.main()
