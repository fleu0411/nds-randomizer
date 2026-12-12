"""Universal true-random wild hook can be turned off without skipping the rest of the pipeline."""
import argparse, json, os, unittest
from unittest import mock
from ndsrand import cli, core

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Species:
    def __init__(self):
        self.ids = [1, 2, 3, 4]
        self.name = {1: 'Bulba', 2: 'Charm', 3: 'Mew', 4: 'Future'}
        self.bst = {i: 300 + i for i in self.ids}
    def gen(self, i):
        return 5 if i == 4 else 1
    def legendary(self, i):
        return i == 3


class FakeRom:
    def __init__(self, data):
        self.d = bytearray(b'CLEAN-ROM')
        self.log = ['overlay ok']


class Handler:
    family = 'TEST'
    already_patched = False
    untested = False
    unsupported = set()
    ORIG_STARTERS = (1, 2, 3)
    def __init__(self, rom):
        self.rom = rom
        self.sp = Species()
        self.calls = []
    def pool(self, legends, max_gen):
        return [i for i in self.sp.ids if self.sp.gen(i) <= max_gen and (legends or not self.sp.legendary(i))]
    def patch_starters(self, starters):
        self.calls.append(('starters', tuple(starters)))
        return ['starters patched']
    def randomize_trainers(self, rng, opts, starters):
        self.calls.append(('trainers', tuple(starters)))
    def patch_wild(self, ids, exclude=()):
        self.calls.append(('wild', tuple(ids), tuple(sorted(exclude))))
        self.rom.d[0] = ord('W')
    def randomize_moves(self, rng, opts, starters):
        self.calls.append(('moves', tuple(starters)))
    def trade_evos_to_level(self):
        self.calls.append(('trade',))
    def randomize_shops(self, rng, opts):
        self.calls.append(('shops',))
    def patch_text(self):
        self.calls.append(('text',))
    def patch_always_run(self):
        self.calls.append(('run',))


class BoomWild(Handler):
    def patch_wild(self, ids, exclude=()):
        raise AssertionError('wild hook applied while disabled: %s %s' % (ids, exclude))


class Patched(Handler):
    already_patched = True


class NoLegendFilter(Handler):
    unsupported = {'wild_exclude_legendaries'}


def pipeline_opts(wild):
    return core.Options(
        seed=99, wild=wild, wild_exclude_legendaries=True, wild_max_gen=4,
        starters=True, trainers=True, moves_levelup=True, trade_evos=True,
        shops=True, fastest_text=True, always_run=True,
    )


def run(opts, handler_cls=Handler):
    holder = {}
    qol_calls = []
    def detect(rom):
        h = handler_cls(rom)
        holder['h'] = h
        return ('Test game [TEST]', h, 'test handler')
    def personal(h, o):
        qol_calls.append(('personal', o.wild, o.exp_multiplier))
        return []
    def pdata(h, o, rng):
        qol_calls.append(('pdata', o.wild_held_items))
        return []
    with mock.patch('ndsrand.core.detect', detect), \
         mock.patch('ndsrand.core.Rom', FakeRom), \
         mock.patch('ndsrand.core.qol.personal_tweaks', personal), \
         mock.patch('ndsrand.core.qol.pokemon_data', pdata):
        logs = []
        out, summary, names = core.randomize(b'input-bytes', opts, logs.append)
    return holder['h'], summary, names, logs, bytes(out), qol_calls


class WildToggleTests(unittest.TestCase):
    def test_default_is_on_and_old_settings_stay_on(self):
        self.assertTrue(core.Options().wild)
        loaded = core.Options.from_dict({'trainers': False, 'seed': 3})
        self.assertTrue(loaded.wild)
        self.assertFalse(loaded.trainers)
        code = core.settings_code(core.Options(trainers=False, seed=3))
        again = core.options_from_code(code)
        self.assertTrue(again.wild)
        self.assertFalse(again.trainers)
        self.assertEqual(again.seed, 3)
        off = core.options_from_code(core.settings_code(core.Options(wild=False, seed=8)))
        self.assertFalse(off.wild)
        self.assertEqual(off.seed, 8)
        # A default code does not encode the on state, so older codes keep the hook on.
        bare = core.options_from_code(core.settings_code(core.Options()))
        self.assertTrue(bare.wild)

    def test_presets_keep_the_hook_on(self):
        folder = os.path.join(ROOT, 'presets')
        files = [n for n in os.listdir(folder) if n.endswith('.json')]
        self.assertGreaterEqual(len(files), 5)
        for name in files:
            with open(os.path.join(folder, name), encoding='utf-8') as fh:
                o = core.Options.from_dict(json.load(fh))
            self.assertTrue(o.wild, name)

    def test_hook_on_filters_pool_and_rest_of_pipeline_runs(self):
        h, summary, names, logs, out, qol_calls = run(pipeline_opts(True))
        kinds = [c[0] for c in h.calls]
        self.assertEqual(kinds, ['starters', 'trainers', 'wild', 'moves', 'trade', 'shops', 'text', 'run'])
        self.assertEqual(h.calls[2], ('wild', (1, 2, 3), (3,)))
        self.assertEqual(summary['wild_species'], 2)
        self.assertEqual(h.calls[0][1], h.calls[1][1])
        self.assertEqual(h.calls[3][1], h.calls[0][1])
        self.assertEqual(len(names), 3)
        self.assertTrue(out.startswith(b'W'))
        self.assertEqual(qol_calls, [('personal', True, 1), ('pdata', False)])
        self.assertTrue(any('overlay ok' in line for line in logs))
        self.assertFalse(any('original tables kept' in line for line in logs))

    def test_hook_off_skips_only_the_wild_patch(self):
        on_h, on_sum, on_names, _, on_out, on_qol = run(pipeline_opts(True))
        h, summary, names, logs, out, qol_calls = run(pipeline_opts(False), BoomWild)
        kinds = [c[0] for c in h.calls]
        self.assertEqual(kinds, ['starters', 'trainers', 'moves', 'trade', 'shops', 'text', 'run'])
        self.assertNotIn('wild_species', summary)
        self.assertIn('true-random wild encounters off (original tables kept)', summary['notes'])
        self.assertTrue(any('universal true-random hook off' in line for line in logs))
        self.assertEqual(names, on_names)
        self.assertEqual(h.calls[0], on_h.calls[0])
        self.assertEqual(h.calls[1], on_h.calls[1])
        self.assertEqual(h.calls[2], on_h.calls[3])  # moves, starters passed through
        self.assertTrue(out.startswith(b'C'))
        self.assertNotEqual(out, on_out)
        self.assertEqual(qol_calls, [('personal', False, 1), ('pdata', False)])
        self.assertEqual(on_qol[0][1], True)
        self.assertNotIn('wild exclude legendaries', ' '.join(summary['notes']))

    def test_generation_filter_and_unsupported_legendary_filter(self):
        h, summary, _, _, _, _ = run(core.Options(seed=1, wild=True, starters=False, trainers=False, wild_max_gen=4))
        self.assertEqual(h.calls, [('wild', (1, 2, 3), ())])
        self.assertEqual(summary['wild_species'], 3)
        h, summary, _, _, _, _ = run(core.Options(
            seed=1, wild=True, starters=False, trainers=False,
            wild_exclude_legendaries=True, wild_max_gen=9), NoLegendFilter)
        self.assertEqual(h.calls, [('wild', (1, 2, 3, 4), ())])
        self.assertTrue(any('wild exclude legendaries' in n for n in summary['notes']))
        h, summary, _, _, _, _ = run(core.Options(
            seed=1, wild=False, starters=False, trainers=False,
            wild_exclude_legendaries=True), NoLegendFilter)
        self.assertEqual(h.calls, [])
        self.assertFalse(any('wild exclude legendaries' in n for n in summary['notes']))

    def test_already_patched_rom_is_still_refused(self):
        for wild in (True, False):
            with self.assertRaises(RuntimeError):
                run(core.Options(seed=1, wild=wild, starters=False, trainers=False), Patched)

    def test_cli_no_wild_and_set(self):
        p = argparse.ArgumentParser()
        cli.add_args(p)
        o = cli.opts_from_args(p.parse_args(['-i', 'in.nds']))
        self.assertTrue(o.wild)
        self.assertTrue(o.starters)
        self.assertTrue(o.trainers)
        o = cli.opts_from_args(p.parse_args(['-i', 'in.nds', '--no-wild', '--no-trainers']))
        self.assertFalse(o.wild)
        self.assertFalse(o.trainers)
        self.assertTrue(o.starters)
        o = cli.opts_from_args(p.parse_args(['-i', 'in.nds', '--set', 'wild=false']))
        self.assertFalse(o.wild)
        o = cli.opts_from_args(p.parse_args(['-i', 'in.nds', '--set', 'wild=true', '--no-wild']))
        self.assertFalse(o.wild)
        path = os.path.join(ROOT, 'presets', 'hard.json')
        o = cli.opts_from_args(p.parse_args(['-i', 'in.nds', '--preset', path, '--no-wild']))
        self.assertFalse(o.wild)
        self.assertEqual(o.difficulty, 'hard')
        help_text = p.format_help()
        self.assertIn('--no-wild', help_text)


class GuiWildToggleTests(unittest.TestCase):
    def setUp(self):
        try:
            import tkinter as tk
            probe = tk.Tk()
            probe.withdraw()
            probe.destroy()
        except Exception as ex:
            self.skipTest('tkinter display unavailable: %s' % ex)
        from ndsrand.gui import App
        self.app = App()
        self.app.withdraw()

    def tearDown(self):
        app = getattr(self, 'app', None)
        if app is not None:
            app.destroy()

    def test_toggle_defaults_on_and_disables_filters(self):
        app = self.app
        self.assertEqual(app.wild_toggle.cget('text'), 'Universal true-random wild encounters')
        self.assertTrue(app.collect().wild)
        self.assertNotIn('disabled', str(app.wild_legend.cget('state')))
        self.assertEqual(str(app.wild_gen.cget('state')), 'readonly')
        app.apply(core.Options(wild=False, wild_exclude_legendaries=True, wild_max_gen=3))
        o = app.collect()
        self.assertFalse(o.wild)
        self.assertTrue(o.wild_exclude_legendaries)
        self.assertEqual(o.wild_max_gen, 3)
        self.assertIn('disabled', str(app.wild_legend.cget('state')))
        self.assertEqual(str(app.wild_gen.cget('state')), 'disabled')
        app.v['wild'].set(True)
        app.sync_wild_filters()
        o = app.collect()
        self.assertTrue(o.wild)
        self.assertTrue(o.wild_exclude_legendaries)
        self.assertEqual(o.wild_max_gen, 3)
        self.assertNotIn('disabled', str(app.wild_legend.cget('state')))
        app.apply(core.Options())
        self.assertTrue(app.collect().wild)
        self.assertFalse(app.collect().wild_exclude_legendaries)


if __name__ == '__main__':
    unittest.main()
