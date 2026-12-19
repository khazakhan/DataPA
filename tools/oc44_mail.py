"""KK-OC4x4RGUN email (user 2026-12-20: own label, sent immediately after the MAIN email).  Usage: python3 tools/oc44_mail.py DATE [--dry]"""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'tools')
DATE = sys.argv[1]; dry = '--dry' in sys.argv
sys.argv = [sys.argv[0], DATE]
import importlib.util as _u
_sp = _u.spec_from_file_location('gaps_mail_mod', 'tools/gaps_mail.py'); g = _u.module_from_spec(_sp); _sp.loader.exec_module(g)
g.oc44_send(DATE, dry=dry)
