NAME       := tummal
REPO_ROOT  := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)
DIST_DIR   := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))
BUILD_DIR  ?= $(DIST_DIR)/build

# Derive VERSION and RELEASE from the nearest git tag (e.g. v0.1.0 or v0.1.0-2).
GIT_TAG        := $(shell git -C "$(REPO_ROOT)" describe --tags --abbrev=0 2>/dev/null)
RAW_VER        := $(patsubst v%,%,$(if $(GIT_TAG),$(GIT_TAG),0.0.0))
TAG_PARTS      := $(subst -, ,$(RAW_VER))
VERSION        ?= $(firstword $(TAG_PARTS))
TAG_REL        := $(word 2,$(TAG_PARTS))
FEDORA_RELEASE ?= $(if $(TAG_REL),$(TAG_REL),1)
ALPINE_PKGREL  ?= $(if $(TAG_REL),$(TAG_REL),0)

TARBALL := $(BUILD_DIR)/$(NAME)-$(VERSION).tar.gz

RPM_TOPDIR       := $(BUILD_DIR)/rpmbuild
ALPINE_BUILD_DIR := $(BUILD_DIR)/alpine

.PHONY: all fedora fedora-prep fedora-srpm alpine tarball show-version clean

all: fedora alpine

show-version:
	@echo "git_tag=$(if $(GIT_TAG),$(GIT_TAG),<none>)"
	@echo "version=$(VERSION)"
	@echo "fedora_release=$(FEDORA_RELEASE)"
	@echo "alpine_pkgrel=$(ALPINE_PKGREL)"

tarball:
	@mkdir -p "$(BUILD_DIR)/$(NAME)-$(VERSION)"
	cp -a "$(REPO_ROOT)/bin" "$(REPO_ROOT)/tummal" "$(REPO_ROOT)/misc" "$(REPO_ROOT)/examples" \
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

alpine: tarball
	@command -v abuild >/dev/null 2>&1 || { \
		echo "error: abuild not found (install alpine-sdk on Alpine)" >&2; exit 1; }
	rm -rf "$(ALPINE_BUILD_DIR)"
	mkdir -p "$(ALPINE_BUILD_DIR)"
	cp "$(TARBALL)" "$(ALPINE_BUILD_DIR)/"
	sed -e "s/@PKGVER@/$(VERSION)/g" -e "s/@PKGREL@/$(ALPINE_PKGREL)/g" \
		"$(DIST_DIR)/alpine/APKBUILD.in" > "$(ALPINE_BUILD_DIR)/APKBUILD"
	cd "$(ALPINE_BUILD_DIR)" && abuild checksum && abuild -r

clean:
	rm -rf "$(BUILD_DIR)"
