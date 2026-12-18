"""Phase 22 invariants and acceptance checks: runs phase22/phase22_test.py (it checks the coach app and, for the built
tracks, the generated client app signed in against the mocked Supabase). Built tracks are binding: TL_P22, default "A"
on release/1.2.8 until Tracks B and C land; unbuilt tracks report PENDING and do not fail."""
import os,sys,subprocess
HERE=os.path.dirname(os.path.abspath(__file__))
env=dict(os.environ);env.setdefault('TL_P22','A,B,C')
rc=subprocess.run([sys.executable,os.path.join(HERE,'phase22','phase22_test.py')],env=env,cwd=HERE).returncode
print('ALL PASSED' if rc==0 else 'NOT ALL PASSED');sys.exit(rc)
