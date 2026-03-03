from phases.phase1 import run_phase1
from phases.phase2 import run_phase2
from phases.phase3 import run_phase3
from phases.phase4 import run_phase4
from phases.phase5 import run_phase5
from phases.phase6 import run_phase6
from phases.phase7 import run_phase7
from phases.phase8 import run_phase8


def run_full_pipeline():
    print("\n🚀 STARTING CSAO SYSTEM PIPELINE\n")

    run_phase1()
    run_phase2()
    run_phase3()
    run_phase4()
    run_phase5()
    run_phase6()
    run_phase7()
    run_phase8()

    print("\n✅ CSAO SYSTEM COMPLETED SUCCESSFULLY\n")


if __name__ == "__main__":
    run_full_pipeline()