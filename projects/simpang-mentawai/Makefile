# DAIDALUS is NASA's and is not included: git clone https://github.com/nasa/daidalus, then make lib in C++/
DAIDALUS ?= /tmp/dai/C++
export DAIDALUS
PY ?= python3
E ?= /tmp/sm_encounters
Z = traffic/tracks_id.npz
W = -Wall -Wextra -Wpedantic -Wconversion -Wshadow -Wfloat-equal
test:
	gcc-14 -std=c99 $(W) -Isrc -c src/daa.c -o /tmp/daa.o
	gcc-14 -std=gnu99 -w -O1 -fsanitize=address,undefined -Isrc src/daa.c test/test_daa.c -lm -o /tmp/daa_t && /tmp/daa_t | grep -v ^TEST
	python3 tools/trace.py
	python3 tools/readme.py --check
coverage:
	rm -rf /tmp/daa_cov && mkdir /tmp/daa_cov && cd /tmp/daa_cov && gcc-14 -std=gnu99 -O0 --coverage -fcondition-coverage -I$(CURDIR)/src -c $(CURDIR)/src/daa.c -o daa.o && gcc-14 -w -I$(CURDIR)/src $(CURDIR)/test/test_daa.c daa.o -lm --coverage -o t && ./t > /dev/null && gcov-14 --conditions -b daa.o | sed -n 2,6p
oracle:
	g++ -O2 -w -Isrc -I$(DAIDALUS)/include test/oracle.cpp $(DAIDALUS)/lib/DAIDALUSv2.0.4.a -o /tmp/daa_o && /tmp/daa_o 20000000 60000
mutation:
	python3 tools/mutate.py $(DAIDALUS)
proof:
	python3 proof/run.py
misra:
	cppcheck --dump --std=c99 -Isrc src/daa.c > /dev/null; python3 $$(find /usr -name misra.py | head -1) src/daa.c.dump; rm -f src/daa.c.dump src/*.ctu-info
target:
	target/run.sh
# every encounter file of the study, from the files in this repository; the hashes must match
encounters:
	mkdir -p $(E)
	$(PY) sim/encounters_id.py $(Z) $(E)/tune.bin 30000 7 tune
	for k in 0 1; do $(PY) sim/encounters_id.py $(Z) $(E)/id$$k.bin 25000 62$$k fresh && $(PY) sim/encounters_id.py $(Z) $(E)/all$$k.bin 25000 66$$k once+fresh && $(PY) sim/encounters_id.py $(Z) $(E)/base$$k.bin 6000 72$$k fresh && $(PY) sim/encounters_id.py $(Z) $(E)/near$$k.bin 12500 82$$k fresh near || exit 1; done
	for k in 0 1 2; do $(PY) sim/encounters.py $(E)/us$$k.bin 20000 930$$k || exit 1; done
	cd $(E) && if [ -f $(CURDIR)/results/encounters.sha256 ]; then sha256sum -c $(CURDIR)/results/encounters.sha256; else sha256sum *.bin > $(CURDIR)/results/encounters.sha256; fi
tune:
	$(PY) sim/tune.py $(E)/tune.bin
risk:
	$(PY) sim/evaluate.py $(E) $(Z) && $(PY) sim/exposure.py $(E)/all0.bin $(Z) > results/exposure.txt && $(PY) sim/ghosts.py $(E)/base0.bin > results/ghosts.txt && $(PY) sim/tables.py && $(PY) tools/readme.py
need:
	$(PY) need/weather.py > results/weather.txt && $(PY) need/range_cost.py > results/range_cost.txt && $(PY) need/stages.py > results/stages.txt
all: test coverage misra target oracle mutation proof encounters risk

.PHONY: need all encounters tune misra target risk test coverage oracle mutation proof
