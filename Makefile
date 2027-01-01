# Die Prüfung ist lokal. Keines dieser Ziele überträgt Firmware.
VORLAGE ?= $(abspath ../../../latex/schreiben_md_pdf_github)
STAND := 7edb8b388b6415de7a03ea506e2b4766c46c6655
NOTIZ := docs/projekt/GalaxyRVR-Praxis
AUFTRAG := docs/projekt/Anforderungsauftrag-V0.2
CURIOSITY := docs/projekt/Anforderungsauftrag-Curiosity-V0.2
LERNBLATT := docs/projekt/Lernübersicht_eine-seite-din-a4
SATZ := .pio/satz/$(STAND)
HOST := .pio/host/rover_test
TREIBER := test/host/rover_test.cpp $(wildcard src/hal/*.cpp src/logic/*.cpp)
QUELLEN := $(TREIBER) src/main.cpp
HOST_FLAGS := -Wall -Wextra -Werror -pedantic -Itest/host -Iinclude -Isrc
ALT := $(wildcard examples/fahrversuche/*.cpp examples/diagnose/*.cpp)
ALT_HOST := $(patsubst examples/%.cpp,$(HOST)-%,$(ALT))
ALT_TESTS := F1 F1_KAL ALT_BUS F4_SERVO
ALT_ECHO := F2 F3 ALT_PAUSE ALT_IMU_WENDE ALT_ECHO_WENDE
HEADERS := $(wildcard test/host/*.h include/*.h src/hal/*.h src/logic/*.h)
FEHLERFAELLE := F1 F2 F3
TESTS := P WEG PID_SPEICHER WEG_RESET PWM RICHTUNG FREI WENDE BLOCKADE ZEIT $(FEHLERFAELLE) \
         F1_ID F1_KAL F1_BUS F1_KURZ F1_TIMEOUT F1_WENDE \
         F2_FAHRT F2_PAUSE F2_WENDE F3_START F3_ZEIT PING UMLAUF FREI_PAUSE BOARD F4_SERVO
XIAO_TESTS := $(TESTS) F4_START F4_PWM
PIO ?= pio
ifneq ($(strip $(AVR_BIN)),)
export AVR_BIN
PIO := PLATFORMIO_EXTRA_SCRIPTS=pre:scripts/avr_path.py $(PIO)
endif

.PHONY: hilfe test test-uno test-xiao test-beispiele fehlerfaelle uno xiao beispiele leitfaeden konventionen html pdf auftrag
.PHONY: curiosity benutzerinfo entwicklerinfo lernuebersicht doku
hilfe:
	@echo "make test          Rechnertests für Uno, XIAO und historische Sketches"
	@echo "make fehlerfaelle  Nur die drei Regressionstests F1, F2 und F3 am Uno-Modell"
	@echo "make uno           Uno und Uno-Debug in GNU++17 bauen"
	@echo "make xiao          XIAO-Fahrprogramm in Release und Debug bauen"
	@echo "make beispiele     Elf getrennte Sketches bauen"
	@echo "make konventionen  Vier Leitfäden vergleichen, Namen und Doxygen prüfen"
	@echo "make html          Doxygen-Dokumentation mit verlinktem Index bauen"
	@echo "make pdf           Praxisheft mit schreiben_md_pdf setzen und prüfen"
	@echo "make auftrag       Firmware-Auftrag V0.2 setzen und prüfen"
	@echo "make curiosity     Lernweg Curiosity V0.2 setzen und prüfen"
	@echo "make benutzerinfo  Einstieg und Fehlermeldungen als PDF"
	@echo "make entwicklerinfo  Umgebung, Build und Testablauf als PDF"
	@echo "make lernuebersicht  Lernblatt auf genau einer DIN-A4-Seite"
	@echo "make doku          HTML und alle sechs aktuellen PDF-Dokumente"

$(HOST) $(HOST)-xiao: $(QUELLEN) $(HEADERS) Makefile
	@mkdir -p $(@D)
	$(CXX) $(HOST_FLAGS) $(if $(filter %-xiao,$@),-std=c++20 -DARDUINO_XIAO_ESP32S3,-std=c++17) $(QUELLEN) -o $@

$(ALT_HOST): $(HOST)-%: examples/%.cpp examples/experiment_guard.h $(TREIBER) $(HEADERS) Makefile
	@mkdir -p $(@D)
	$(CXX) $(HOST_FLAGS) -std=c++17 $(TREIBER) $< -o $@

# Eigene Prozesse setzen den internen Zustand von setup(), loop() und der HAL zurück.
test: test-uno test-xiao test-beispiele

test-uno: faelle := $(TESTS)
test-xiao: faelle := $(XIAO_TESTS)
fehlerfaelle: faelle := $(FEHLERFAELLE)
test-xiao: $(HOST)-xiao
test-uno fehlerfaelle: $(HOST)
test-uno test-xiao fehlerfaelle:
	@result=0; for id in $(faelle); do $< "$$id" || result=1; done; exit $$result
	@echo "$@ · $(words $(faelle)) Rechnertests bestanden. Kein Nachweis am Fahrzeug."

test-beispiele: $(ALT_HOST)
	@set -e; n=0; for exe in $^; do \
	  echo "$$exe"; faelle="$(ALT_TESTS)"; \
	  case "$$exe" in */Odometrie-Kalibrierung|*/Hardware-Gesamtdiagnose) ;; \
	    *) faelle="$$faelle $(ALT_ECHO)" ;; esac; \
	  for id in $$faelle; do "$$exe" "$$id"; n=$$((n+1)); done; \
	done; echo "$@ · $$n Rechnertests bestanden. Kein Nachweis am Fahrzeug."

uno:
	$(PIO) run -e uno -e uno-debug

xiao:
	$(PIO) run -e xiao_esp32s3 -e xiao_esp32s3-debug

beispiele:
	$(PIO) run -c examples/platformio.ini

auftrag:
	@$(MAKE) -s pdf NOTIZ=$(AUFTRAG)

curiosity:
	@$(MAKE) -s pdf NOTIZ=$(CURIOSITY)

benutzerinfo:
	@$(MAKE) -s pdf NOTIZ=docs/projekt/Benutzerinfo

entwicklerinfo:
	@$(MAKE) -s pdf NOTIZ=docs/projekt/Entwicklerinfo

lernuebersicht:
	@$(MAKE) -s pdf NOTIZ=$(LERNBLATT)

# Die Dokumente verwenden dasselbe Satzverzeichnis nacheinander.
doku: html
	@$(MAKE) -s pdf
	@$(MAKE) -s auftrag
	@$(MAKE) -s curiosity
	@$(MAKE) -s benutzerinfo
	@$(MAKE) -s entwicklerinfo
	@$(MAKE) -s lernuebersicht

leitfaeden:
	@set -e; files="$$(git -C "$(VORLAGE)" ls-tree --name-only -r $(STAND) -- docs/konventionen/)"; \
	test "$$(printf '%s\n' "$$files" | wc -l)" -eq 4; \
	for file in $$files; do \
	  expected="$$(git -C "$(VORLAGE)" rev-parse "$(STAND):$$file")"; \
	  test "$$(git hash-object --no-filters "$$file")" = "$$expected" || { echo "Abweichung in $$file"; exit 1; }; \
	  echo "Original bestätigt  $$file"; \
	done

konventionen: leitfaeden
	@bash scripts/konventionen.sh

html:
	doxygen Doxyfile
	python3 scripts/doxy_index.py

# Ein eigener Arbeitsordner hält alte Notizen und gekaufte Datenblätter aus dem PDF-Build.
pdf:
	@mkdir -p $(SATZ)/docs/projekt
	@git -C "$(VORLAGE)" archive $(STAND) Makefile latex > $(SATZ)/vorlage.tar
	@tar -xf $(SATZ)/vorlage.tar -C $(SATZ)
	@cp $(NOTIZ).md $(SATZ)/$(NOTIZ).md
ifeq ($(NOTIZ),$(LERNBLATT))
	@# Nur das einseitige Lernblatt braucht kein Inhaltsverzeichnis.
	@printf '%s\n' 'PANDOC_OPTS := $$(filter-out --toc,$$(PANDOC_OPTS))' | \
	  $(MAKE) -s -B -C $(SATZ) -f Makefile -f - $(NOTIZ).pdf
	@LC_ALL=C pdfinfo "$(SATZ)/$(NOTIZ).pdf" | awk \
	  '/^Pages:/ {pages=$$2} /^Page size:/ {a4=($$0 ~ /\(A4\)/ && $$3 < $$5)} \
	  END {if (pages!=1 || !a4) {print "Lernübersicht muss genau eine A4-Hochformatseite haben."; exit 1}}'
else ifeq ($(NOTIZ),docs/projekt/Entwicklerinfo)
	@# Die Downloadtitel sollen direkt anklickbar bleiben. Der Vorlagenfilter verschiebt Weblinks in Fußnoten.
	@printf '%s\n' 'PANDOC_OPTS := $$(filter-out --lua-filter=$$(FILTER_LINKS),$$(PANDOC_OPTS))' | \
	  $(MAKE) -s -B -C $(SATZ) -f Makefile -f - $(NOTIZ).pdf
else
	@$(MAKE) -s -B -C $(SATZ) $(NOTIZ).pdf
endif
	@qpdf --check $(SATZ)/$(NOTIZ).pdf
	@qpdf --json=2 --json-key=qpdf $(SATZ)/$(NOTIZ).pdf | python3 $(SATZ)/latex/linkziele.py
	@cp $(SATZ)/$(NOTIZ).pdf $(NOTIZ).pdf
	@pdfinfo $(NOTIZ).pdf | grep -E '^Pages:|^Page size:'
