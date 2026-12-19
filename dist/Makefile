NAME       := tummal
REPO_ROOT  := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
DIST_DIR   := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
BUILD_DIR  ?= $(DIST_DIR)/build

# Derive VERSION and RELEASE from git tags:
#   - HEAD on a tag:   version=<tag>, fedora_release=0, alpine_pkgver=<tag>, alpine_pkgrel=0
#   - HEAD after tag:  version=<closest tag>, fedora_release=<commits>.<hash> (spec appends %{?dist}),
#                      alpine_pkgver=<closest tag>_p<commits>, alpine_pkgrel=0
#   - No tag found:    version=0.0.0, fedora_release=<commits>.<hash>,
#                      alpine_pkgver=0.0.0_p<commits>, alpine_pkgrel=0
GIT_DESCRIBE := $(shell git -C "$(REPO_ROOT)" describe --tags --long 2>/dev/null)
ifneq ($(GIT_DESCRIBE),)
  GIT_TAG        := $(shell printf '%s\n' '$(GIT_DESCRIBE)' | sed 's/-[0-9]*-g[0-9a-f]*$$//')
  GIT_DISTANCE   := $(shell printf '%s\n' '$(GIT_DESCRIBE)' | sed 's/.*-\([0-9]*\)-g[0-9a-f]*$$/\1/')
  GIT_HASH       := $(shell printf '%s\n' '$(GIT_DESCRIBE)' | sed 's/.*-g\([0-9a-f]*\)$$/\1/')
  VERSION        ?= $(patsubst v%,%,$(GIT_TAG))
  ifeq ($(GIT_DISTANCE),0)
    FEDORA_RELEASE ?= 0
    ALPINE_PKGVER  ?= $(VERSION)
    ALPINE_PKGREL  ?= 0
  else
    FEDORA_RELEASE ?= $(GIT_DISTANCE).$(GIT_HASH)
    ALPINE_PKGVER  ?= $(VERSION)_p$(GIT_DISTANCE)
    ALPINE_PKGREL  ?= 0
  endif
else
  GIT_TAG        :=
  GIT_DISTANCE   := $(shell git -C "$(REPO_ROOT)" rev-list --count HEAD 2>/dev/null || echo 0)
  GIT_HASH       := $(shell git -C "$(REPO_ROOT)" rev-parse --short HEAD 2>/dev/null)
  VERSION        ?= 0.0.0
  FEDORA_RELEASE ?= $(if $(GIT_HASH),$(GIT_DISTANCE).$(GIT_HASH),0)
  ALPINE_PKGVER  ?= $(if $(filter-out 0,$(GIT_DISTANCE)),$(VERSION)_p$(GIT_DISTANCE),$(VERSION))
  ALPINE_PKGREL  ?= 0
endif

TARBALL := $(BUILD_DIR)/$(NAME)-$(VERSION).tar.gz

RPM_TOPDIR       := $(BUILD_DIR)/rpmbuild
ALPINE_BUILD_DIR := $(BUILD_DIR)/alpine

.PHONY: all fedora fedora-prep fedora-srpm alpine alpine-prep tarball show-version clean

all: fedora alpine

show-version:
	@echo "git_tag=$(if $(GIT_TAG),$(GIT_TAG),<none>)"
	@echo "git_distance=$(GIT_DISTANCE)"
	@echo "git_hash=$(if $(GIT_HASH),$(GIT_HASH),<none>)"
	@echo "version=$(VERSION)"
	@echo "fedora_release=$(FEDORA_RELEASE)"
	@echo "alpine_pkgver=$(ALPINE_PKGVER)"
	@echo "alpine_pkgrel=$(ALPINE_PKGREL)"

tarball:
	@mkdir -p "$(BUILD_DIR)/$(NAME)-$(VERSION)"
	cp -a "$(REPO_ROOT)/bin" "$(REPO_ROOT)/tummal" "$(REPO_ROOT)/misc" "$(REPO_ROOT)/man" "$(REPO_ROOT)/examples" \
		"$(BUILD_DIR)/$(NAME)-$(VERSION)/"
	COPYFILE_DISABLE=1 tar \
		--exclude='__pycache__' --exclude='*.py[cod]' \
		--exclude='._*' --exclude='.DS_Store' \
		-czf "$(TARBALL)" -C "$(BUILD_DIR)" "$(NAME)-$(VERSION)"
	rm -rf "$(BUILD_DIR)/$(NAME)-$(VERSION)"

fedora-prep: tarball
	mkdir -p "$(RPM_TOPDIR)/BUILD" "$(RPM_TOPDIR)/RPMS" \
		"$(RPM_TOPDIR)/SOURCES" "$(RPM_TOPDIR)/SPECS" "$(RPM_TOPDIR)/SRPMS"
	cp "$(TARBALL)" "$(RPM_TOPDIR)/SOURCES/"
	sed -e "s/%{tummal_version}/$(VERSION)/g" -e "s/%{tummal_release}/$(FEDORA_RELEASE)/g" \
		"$(DIST_DIR)/fedora/$(NAME).spec" > "$(RPM_TOPDIR)/SPECS/$(NAME).spec"

fedora-srpm: fedora-prep
	@command -v rpmbuild >/dev/null 2>&1 || { \
		echo "error: rpmbuild not found (install rpm-build on Fedora)" >&2; exit 1; }
	rpmbuild --define "_topdir $(RPM_TOPDIR)" \
		-bs "$(RPM_TOPDIR)/SPECS/$(NAME).spec"
	@echo "Built SRPMs under: $(RPM_TOPDIR)/SRPMS"

fedora: fedora-prep
	@command -v rpmbuild >/dev/null 2>&1 || { \
		echo "error: rpmbuild not found (install rpm-build on Fedora)" >&2; exit 1; }
	rpmbuild --define "_topdir $(RPM_TOPDIR)" \
		-ba "$(RPM_TOPDIR)/SPECS/$(NAME).spec"
	@echo "Built RPMs under: $(RPM_TOPDIR)/RPMS"

alpine-prep: tarball
	rm -rf "$(ALPINE_BUILD_DIR)"
	mkdir -p "$(ALPINE_BUILD_DIR)"
	cp "$(TARBALL)" "$(ALPINE_BUILD_DIR)/"
	sed -e "s/@PKGVER@/$(ALPINE_PKGVER)/g" \
		-e "s/@PKGREL@/$(ALPINE_PKGREL)/g" \
		-e "s/@SRCVER@/$(VERSION)/g" \
		"$(DIST_DIR)/alpine/APKBUILD.in" > "$(ALPINE_BUILD_DIR)/APKBUILD"

alpine: alpine-prep
	@command -v abuild >/dev/null 2>&1 || { \
		echo "error: abuild not found (install alpine-sdk on Alpine)" >&2; exit 1; }
	cd "$(ALPINE_BUILD_DIR)" && abuild checksum && abuild -r

clean:
	rm -rf "$(BUILD_DIR)"
