"""Pacote avulso: pro-player que é adversário no Modo Carreira só depois de vencer a etapa dele."""
import unittest

from dota86 import load_catalog, pve

CAT = load_catalog()


class SingleLockTests(unittest.TestCase):
    def test_trava_some_conforme_as_etapas_caem(self):
        first = pve.career_pros(CAT)
        self.assertEqual(set(pve.locked_singles(CAT, 0)), set(first))
        self.assertEqual(pve.locked_singles(CAT, pve.STAGE_COUNT), {})
        pid, stage = max(first.items(), key=lambda x: x[1])
        self.assertIn(pid, pve.locked_singles(CAT, stage - 1))
        self.assertNotIn(pid, pve.locked_singles(CAT, stage))

    def test_conta_nova_tem_pro_livre_em_toda_posicao(self):
        locked = pve.locked_singles(CAT, 0)
        self.assertEqual({p.position for p in CAT.pros.values() if p.id not in locked}, {1, 2, 3, 4, 5})


if __name__ == "__main__":
    unittest.main()
