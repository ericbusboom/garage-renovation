"""Regression checks for web shear versus flange geometry."""
import unittest
import sections
import codecheck


class WebAreaTests(unittest.TestCase):
    def test_rolled_shapes(self):
        for name, shape in sections.W_SHAPES.items():
            with self.subTest(name=name):
                s = sections.get(name)
                self.assertEqual(s.t, shape['tf'])
                self.assertEqual(s.tw, shape['tw'])
                self.assertAlmostEqual(codecheck.shear_capacity(s, 50), .9*.6*50*shape['d']*shape['tw'])

    def test_custom_shape(self):
        shape = dict(sections.W_SHAPES['W12X16'], tw=.19)
        s = sections.wide_flange('comparison', **shape)
        self.assertAlmostEqual(codecheck.shear_capacity(s, 50), .9*.6*50*12*.19)

    def test_hss_unchanged(self):
        s = sections.hss_square(3, .1875)
        self.assertAlmostEqual(codecheck.shear_capacity(s, 50), .9*.6*50*2*(3-3*s.t)*s.t)
