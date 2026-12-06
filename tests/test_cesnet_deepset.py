"""The masked Deep Sets control ignores packet order and matches SNN size."""
import unittest

try:
    import torch
except ImportError:
    torch = None


@unittest.skipIf(torch is None, 'torch is optional in the repository test environment')
class DeepSetTests(unittest.TestCase):
    def test_permutation_invariance_and_snn_parameter_match(self):
        from research.reliability_reset.experiments.communication_telemetry.smoke_cesnet_cuda_models import DeepSet, Snn

        torch.manual_seed(19)
        model = DeepSet(180).eval()
        snn = Snn(180)
        self.assertEqual(sum(p.numel() for p in model.parameters()), 6100)
        self.assertEqual(sum(p.numel() for p in snn.parameters()), 6100)

        x = torch.randn(5, 30, 4)
        mask = torch.zeros(5, 30, dtype=torch.bool)
        for row, count in enumerate((30, 19, 7, 2, 1)):
            mask[row, :count] = True
        x[~mask] = 0
        permutation = torch.randperm(30)
        with torch.inference_mode():
            original = model(x, mask)
            permuted = model(x[:, permutation], mask[:, permutation])
        torch.testing.assert_close(original, permuted, rtol=1e-6, atol=1e-6)


if __name__ == '__main__':
    unittest.main()
