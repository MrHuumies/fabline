PY ?= .venv/bin/python

.PHONY: test lint smoke dataset benchmark suite shared-suite benchmark-v02 benchmark-v02-check benchmark-v03 benchmark-v03-check benchmark-v07 benchmark-v07-check benchmark-v08 benchmark-v08-check benchmark-v09 benchmark-v09-check benchmark-v10 benchmark-v10-check benchmark-v11 benchmark-v12 benchmark-v12-check benchmark-v13 benchmark-v13-check benchmark-v14 benchmark-v14-check benchmark-v15 benchmark-v15-check benchmark-v16 benchmark-v16-check benchmark-v17 benchmark-v17-check benchmark-v18 benchmark-v18-check benchmark-v19 benchmark-v19-check root-cause edge-recovery active-intervention latent-confounder latent-edge latent-cluster order-arrival benchmark-v11-check wizard planning-transition planning-transition-ensemble planning-transition-two-step generative-audit efficiency production-mix order-planning order-control order-rl sequential-crew crew-communication layout-shift stochastic-fault pomdp-maintenance spatial-v07 merge-composition planning-nonlinear replay-browser task-cards maintenance-calibration crew-decentralized-compact crew-decentralized-ctde render-install render play demo human-bc fault-benchmark fault-recovery fault-power power-benchmark power-allocation power-allocation-stochastic perf

test:
	$(PY) -m pytest -q

lint:
	$(PY) -m ruff check src tests
	$(PY) -m mypy src

smoke:
	$(PY) -m fabline smoke --ticks 200

dataset:
	$(PY) -m fabline dataset --episodes 100 --out datasets/factory-debug-v0.1

benchmark:
	$(PY) -m fabline benchmark --dataset datasets/factory-debug-v0.1 --out results/m1-benchmark

suite:
	$(PY) -m fabline suite --out results/m2-suite --episodes 50

shared-suite:
	$(PY) -m fabline shared-suite --out results/factory-v0.1

benchmark-v02:
	$(PY) -m fabline benchmark-v02 --out results/factory-v0.2

benchmark-v02-check:
	$(PY) -m fabline benchmark-v02 --out results/factory-v0.2 --check-expected benchmarks/factory-v0.2/expected/summary.json

benchmark-v03:
	$(PY) -m fabline benchmark-v03 --out results/factory-v0.3

benchmark-v03-check:
	$(PY) -m fabline benchmark-v03 --out results/factory-v0.3 --check-expected benchmarks/factory-v0.3/expected/summary.json

wizard:
	$(PY) -m fabline wizard

planning-transition:
	$(PY) -m fabline planning-transition --out results/planning-transition --seeds 49000,49001,49002,49003,49004 --train-seeds 8 --eval-seeds 2 --max-sequences 256

planning-transition-ensemble:
	$(PY) -m fabline planning-transition-ensemble --out results/planning-transition-ensemble --seeds 49000,49001,49002,49003,49004 --train-seeds 8 --eval-seeds 2 --max-sequences 256 --members 8 --beta 1.0

planning-transition-two-step:
	$(PY) -m fabline planning-transition-two-step --out results/planning-transition-two-step --seeds 49000,49001,49002,49003,49004 --train-seeds 8 --eval-seeds 2 --max-sequences 256

generative-audit:
	$(PY) -m fabline generative-audit --out results/generative-audit --seeds 100 --seed-start 1000

efficiency:
	$(PY) -m fabline efficiency --out results/efficiency --repeats 3 --world-ticks 1000

production-mix:
	$(PY) -m fabline production-mix --out results/production-mix --seeds 70000,70001,70002,70003,70004 --episodes 5 --q-episodes 50

order-planning:
	$(PY) -m fabline order-planning --out results/order-planning --seeds 74000,74001,74002,74003,74004

order-control:
	$(PY) -m fabline order-control --out results/order-control --seeds 72000,72001,72002,72003,72004 --episodes 5 --q-episodes 100

order-arrival:
	$(PY) -m fabline order-arrival --out results/order-arrival

order-rl:
	$(PY) -m fabline order-rl --out results/order-rl --seeds 77000,77001,77002,77003,77004 --ppo-seeds 0,1,2 --ppo-steps 10000 --bc-episodes 100

sequential-crew:
	$(PY) -m fabline sequential-crew --out results/sequential-crew --seeds 110150,110151,110152,110153,110154 --targets 5 --episodes 5 --q-episodes 500 --bc-episodes 50

crew-communication:
	$(PY) -m fabline crew-communication --out results/crew-communication --seeds 120010,120011,120012,120013,120014

layout-shift:
	$(PY) -m fabline layout-shift --out results/layout-shift --observation layout-summary --normalize-target

stochastic-fault:
	$(PY) -m fabline stochastic-fault --out results/stochastic-fault --episodes 60 --seed-start 60000

pomdp-maintenance:
	$(PY) -m fabline pomdp-maintenance --out results/pomdp-maintenance

spatial-v07:
	$(PY) -m fabline spatial-v07 --out results/factory-v0.7

benchmark-v07:
	$(PY) -m fabline spatial-v07 --out results/factory-v0.7

benchmark-v07-check:
	$(PY) -m fabline spatial-v07 --out results/factory-v0.7 --check-expected benchmarks/factory-v0.7/expected/summary.json

merge-composition:
	$(PY) -m fabline merge-composition --out results/merge-composition

planning-nonlinear:
	$(PY) -m fabline planning-nonlinear --out results/planning-nonlinear

benchmark-v12:
	$(PY) -m fabline benchmark-v12 --out results/factory-v0.12

benchmark-v12-check:
	$(PY) -m fabline benchmark-v12 --out results/factory-v0.12 --check-expected benchmarks/factory-v0.12/expected/summary.json

benchmark-v13:
	$(PY) -m fabline benchmark-v13 --out results/factory-v0.13

benchmark-v13-check:
	$(PY) -m fabline benchmark-v13 --out results/factory-v0.13 --check-expected benchmarks/factory-v0.13/expected/summary.json

benchmark-v14:
	$(PY) -m fabline benchmark-v14 --out results/factory-v0.14

benchmark-v14-check:
	$(PY) -m fabline benchmark-v14 --out results/factory-v0.14 --check-expected benchmarks/factory-v0.14/expected/summary.json

benchmark-v15:
	$(PY) -m fabline benchmark-v15 --out results/factory-v0.15

benchmark-v15-check:
	$(PY) -m fabline benchmark-v15 --out results/factory-v0.15 --check-expected benchmarks/factory-v0.15/expected/summary.json

benchmark-v16:
	$(PY) -m fabline benchmark-v16 --out results/factory-v0.16

benchmark-v16-check:
	$(PY) -m fabline benchmark-v16 --out results/factory-v0.16 --check-expected benchmarks/factory-v0.16/expected/summary.json

benchmark-v17:
	$(PY) -m fabline benchmark-v17 --out results/factory-v0.17

benchmark-v17-check:
	$(PY) -m fabline benchmark-v17 --out results/factory-v0.17 --check-expected benchmarks/factory-v0.17/expected/summary.json

benchmark-v18:
	$(PY) -m fabline benchmark-v18 --out results/factory-v0.18

benchmark-v18-check:
	$(PY) -m fabline benchmark-v18 --out results/factory-v0.18 --check-expected benchmarks/factory-v0.18/expected/summary.json

benchmark-v19:
	$(PY) -m fabline benchmark-v19 --out results/factory-v0.19

benchmark-v19-check:
	$(PY) -m fabline benchmark-v19 --out results/factory-v0.19 --check-expected benchmarks/factory-v0.19/expected/summary.json

benchmark-v09:
	$(PY) -m fabline benchmark-v09 --out results/factory-v0.9

benchmark-v09-check:
	$(PY) -m fabline benchmark-v09 --out results/factory-v0.9 --check-expected benchmarks/factory-v0.9/expected/summary.json

benchmark-v10:
	$(PY) -m fabline benchmark-v10 --out results/factory-v0.10

benchmark-v10-check:
	$(PY) -m fabline benchmark-v10 --out results/factory-v0.10 --check-expected benchmarks/factory-v0.10/expected/summary.json

junction-route:
	$(PY) -m fabline junction-route --out results/junction-route

benchmark-v11:
	$(PY) -m fabline benchmark-v11 --out results/factory-v0.11

benchmark-v11-check:
	$(PY) -m fabline benchmark-v11 --out results/factory-v0.11 --check-expected benchmarks/factory-v0.11/expected/summary.json

benchmark-v08:
	$(PY) -m fabline benchmark-v08 --out results/factory-v0.8

benchmark-v08-check:
	$(PY) -m fabline benchmark-v08 --out results/factory-v0.8 --check-expected benchmarks/factory-v0.8/expected/summary.json

root-cause:
	$(PY) -m fabline root-cause --out results/root-cause

edge-recovery:
	$(PY) -m fabline edge-recovery --out results/edge-recovery

active-intervention:
	$(PY) -m fabline active-intervention --out results/active-intervention

latent-confounder:
	$(PY) -m fabline latent-confounder --out results/latent-confounder

latent-edge:
	$(PY) -m fabline latent-edge --out results/latent-edge

latent-cluster:
	$(PY) -m fabline latent-cluster --out results/latent-cluster

replay-browser:
	$(PY) -m fabline replay-browser --root datasets --limit 20

task-cards:
	$(PY) -m fabline task-cards

maintenance-calibration:
	$(PY) -m fabline maintenance-calibration --out results/maintenance-calibration --episodes 60 --seed-start 61000 --horizon 10 --maintenance-probability 0.05

crew-decentralized-compact:
	$(PY) -m fabline crew-decentralized-compact --out results/crew-decentralized-compact --seeds 56000,56001,56002,56003,56004 --q-seeds 0,1,2 --train-episodes 1000 --train-seed-start 60000

crew-decentralized-ctde:
	$(PY) -m fabline crew-decentralized-ctde --out results/crew-decentralized-ctde --seeds 56000,56001,56002,56003,56004 --q-seeds 0,1,2 --train-episodes 1000 --train-seed-start 60000 --warmup-episodes 50

render-install:
	.tools/uv pip install --python .venv/bin/python -e ".[render]"

render:
	$(PY) -m fabline render --config configs/factory_shared.toml

play:
	$(PY) -m fabline play --out datasets/human-control-v0.1

demo:
	$(PY) -m fabline demo --episodes 10 --out datasets/demo-control-v0.1

human-bc:
	$(PY) -m fabline human-bc --dataset datasets/demo-control-v0.1 --out results/human-bc

fault-benchmark:
	$(PY) -m fabline fault-benchmark --out results/fault-benchmark

fault-recovery:
	$(PY) -m fabline fault-recovery --out results/fault-recovery

fault-power:
	$(PY) -m fabline fault-power --out results/fault-power --episodes 5 --train-episodes 200 --capacity 5 --threshold 5 --repair-ticks 30 --success-score 90

power-benchmark:
	$(PY) -m fabline power-benchmark --out results/power-benchmark

power-allocation:
	$(PY) -m fabline power-allocation --out results/power-allocation

wire-repair:
	$(PY) -m fabline wire-repair --out results/wire-repair --episodes 5 --train-episodes 300 --seeds 200,201,202,203,204 --train-seed-start 5000 --repair-ticks 60 --repair-cost 1.0

wire-maintenance:
	$(PY) -m fabline wire-maintenance --out results/wire-maintenance --episodes 5 --train-episodes 200 --seeds 300,301,302,303,304 --train-seed-start 6000

preventive-fault:
	$(PY) -m fabline preventive-fault --out results/preventive-fault --episodes 5 --train-episodes 500 --seeds 400,401,402,403,404 --train-seed-start 7000

preventive-threshold:
	$(PY) -m fabline preventive-threshold --out results/preventive-threshold --train-episodes 50 --seeds 700,701,702,703,704 --train-seed-start 9000

crew-schedule:
	$(PY) -m fabline crew-schedule --out results/crew-schedule --episodes 5 --train-episodes 500 --seeds 800,801,802,803,804 --train-seed-start 15000

multi-crew:
	$(PY) -m fabline multi-crew --out results/multi-crew --episodes 5 --train-episodes 500 --seeds 1000,1001,1002,1004,1005 --train-seed-start 30000

crew-robustness:
	$(PY) -m fabline crew-robustness --out results/crew-robustness --seeds 3000,3001,3002,3003,3004,3005,3006,3007,3008,3009,3010,3011,3012,3013,3014,3015,3016,3017,3018,3019,3020,3021,3022,3023,3024,3025,3026,3027,3028,3029,3030,3031,3032,3033,3034,3035,3036,3037,3038,3039 --q-seeds 0,1,2,3,4 --train-episodes 500 --train-seed-start 40000

crew-replan:
	$(PY) -m fabline crew-replan --out results/crew-replan --seeds 5000,5001,5002,5003,5004,5005,5006,5007,5008,5009 --q-seeds 0,1,2,3,4 --train-episodes 1000 --train-seed-start 45000

crew-layouts:
	$(PY) -m fabline crew-layouts --out results/crew-layouts --seeds 6000,6001,6002,6003,6004,6005,6006,6007,6008,6009 --train-episodes 500 --train-seed-start 55000

crew-replan-layouts:
	$(PY) -m fabline crew-replan-layouts --out results/crew-replan-layouts --seeds 7000,7001,7002,7003,7004,7005,7006,7007,7008,7009 --q-seeds 0,1,2 --train-episodes 500 --train-seed-start 65000

crew-layout-q:
	$(PY) -m fabline crew-layout-q --out results/crew-layout-q --seeds 8000,8001,8002,8003,8004,8005,8006,8007,8008,8009 --q-seeds 0,1,2 --compact-episodes 2000 --tabular-episodes 500 --train-seed-start 80000

crew-layout-ensemble:
	$(PY) -m fabline crew-layout-ensemble --out results/crew-layout-ensemble --seeds 9000,9001,9002,9003,9004,9005,9006,9007,9008,9009 --q-seeds 0,1,2 --episodes 2000 --train-seed-start 80000

crew-visibility:
	$(PY) -m fabline crew-visibility --out results/crew-visibility --seeds 10000,10001,10002,10003,10004 --radius 16 --ages 30,60

crew-private:
	$(PY) -m fabline crew-private --out results/crew-private --seeds 13000,13001,13002,13003,13004 --radius 16 --report-age 60

crew-budget:
	$(PY) -m fabline crew-budget --out results/crew-budget --seeds 16000,16001,16002,16003,16004 --radius 16

crew-multi-orphan:
	$(PY) -m fabline crew-multi-orphan --out results/crew-multi-orphan --seeds 11000,11001,11002,11003,11004

crew-triage:
	$(PY) -m fabline crew-triage --out results/crew-triage --seeds 12000,12001,12002,12003,12004

crew-replacement:
	$(PY) -m fabline crew-replacement --out results/crew-replacement --seeds 19000,19001,19002,19003,19004

crew-three:
	$(PY) -m fabline crew-three --out results/crew-three --seeds 22000,22001,22002,22003,22004

crew-three-replan:
	$(PY) -m fabline crew-three-replan --out results/crew-three-replan --seeds 24000,24001,24002,24003,24004

power-allocation-stochastic:
	$(PY) -m fabline power-allocation --out results/power-allocation/stochastic --episodes 5 --train-episodes 100 --load-jitter 30 --capacity-jitter 20 --variation-period 20

perf:
	FABLINE_PERF=1 $(PY) -m pytest tests/perf -q
