import unittest
from types import SimpleNamespace as D
from observe import Witness, steps
from lighting_gui import match_port,serial_key
class Extra(unittest.TestCase):
    def test_old(self):
        b=Witness()
        b.start(7)
        b.feed('[B] id=7 ADC=1753 T=1753 groups=2')
        self.assertEqual(b.light,'ON')
        self.assertIsNone(b.dropped)
        b.start(8)
        b.feed('[B] id=7 ADC=2700 T=1753 groups=3')
        self.assertIsNone(b.adc)
    def test_scenario(self):
        b=Witness()
        b.start(45)
        b.feed('[BSTAT] DEMO 45 2 2 1 2650 1753')
        self.assertEqual((b.light,b.verifies,b.dropped),('ON',2,2))
        self.assertEqual(steps('RESULT_TIMEOUT','1',[]),['done']*4+['fail'])
        b.feed('[B] START GPIO4 ADC1_CH3')
        self.assertIsNone(b.adc)
    def test_adc(self):
        b=Witness()
        b.start(85)
        b.feed('[BSTAT] LIVE 85 1 0 1 -1 1753')
        self.assertEqual(b.light,'UNKNOWN')
        self.assertEqual(steps('SENSOR_ERROR','1',[]),['done']*5)
    def test_id(self):
        p=D(vid=1,pid=2,serial_number='abc',device='COM4')
        q=D(vid=1,pid=2,serial_number='xyz',device='COM7')
        self.assertIsNone(match_port([q],serial_key(p)))
        self.assertIsNone(match_port([p,p],serial_key(p)))
        self.assertEqual(match_port([p,q],serial_key(p)),'COM4')
        self.assertIsNone(match_port([p,q],None))
    def test_milestones(self):
        for count,phase in enumerate(('READY_TIMEOUT','FRESH_TIMEOUT','DONE_TIMEOUT','RESULT_TIMEOUT'),1):
            self.assertEqual(steps(phase,'1' if count>2 else '0',[]).index('fail'),count)


class SensorMonitor(unittest.TestCase):
    def setUp(self):
        self.b = Witness()
        self.b.start(319)
        self.b.feed('[BSTAT] DEMO 319 2 2 1 1669 1470')
        self.assertEqual(self.b.light, 'ON')

    def test_wifi_loss_ends_observation(self):
        self.b.feed('[B] Wi-Fi lost; Reconnecting.')
        self.assertEqual(self.b.wifi, 'DOWN')
        self.assertIsNone(self.b.adc)
        self.assertIsNone(self.b.dropped)
        self.b.feed('[B] LINK UP')
        self.b.feed('[B] id=319 ADC=1669 T=1470 groups=1')
        self.assertEqual(self.b.light, 'UNKNOWN')
        self.b.start(320)
        self.b.feed('[B] id=320 ADC=1453 T=1470 groups=2')
        self.assertEqual(self.b.light, 'OFF')

    def test_incomplete_status_clears_same_id(self):
        # B retains the command ID across a link reset, but discards the sample.
        self.b.feed('[BSTAT] DEMO 319 0 0 0 -1 1470')
        self.assertIsNone(self.b.adc)
        self.assertEqual(self.b.light, 'UNKNOWN')
        self.assertEqual(self.b.device_threshold, 1470)

    def test_invalid_sensor_values(self):
        for msg in ('[B] id=319 ADC=4096 T=1470 groups=2',
                    '[BSTAT] DEMO 319 1 0 1 -2 1470',
                    '[BSTAT] DEMO 319 1 0 1 1669 0'):
            with self.subTest(msg=msg):
                self.b.feed(msg)
                self.assertIsNone(self.b.adc)
                self.assertEqual(self.b.light, 'UNKNOWN')
                self.assertEqual(self.b.device_threshold, 1470)

    def test_adc_limits_and_failure(self):
        for adc, light in ((0, 'OFF'), (1469, 'OFF'), (1470, 'ON'),
                           (4095, 'ON'), (-1, 'UNKNOWN')):
            self.b.feed(f'[BSTAT] DEMO 319 1 0 1 {adc} 1470')
            self.assertEqual((self.b.adc, self.b.light), (adc, light))

    def test_silent_usb_does_not_supply_live_reading(self):
        self.assertTrue(self.b.has_sample(319, self.b.last + 2.9))
        self.assertFalse(self.b.has_sample(319, self.b.last + 3))
        self.assertFalse(self.b.has_sample(320, self.b.last))
        self.b.last -= 3.1
        self.b.feed('[B] TX HB B 13 21000')
        self.assertIsNone(self.b.adc)
