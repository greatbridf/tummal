Name:           tummal
Version:        %{tummal_version}
Release:        %{tummal_release}%{?dist}
Summary:        Simple declarative tunnel configurator

License:        MIT
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  systemd-rpm-macros
Requires:       python3
Requires:       iproute

%description
Tummal configures network interfaces and tunnels (such as GRE and loopback
addresses) from a simple declarative configuration file using iproute2.

%prep
%autosetup

%build
# Pure Python package; nothing to compile.

%install
install -D -m 0755 bin/tummal %{buildroot}%{_bindir}/tummal
install -d %{buildroot}%{python3_sitelib}/tummal
cp -a tummal/. %{buildroot}%{python3_sitelib}/tummal/
install -D -m 0644 misc/tummal.service %{buildroot}%{_unitdir}/tummal.service

%post
%systemd_post tummal.service

%preun
%systemd_preun tummal.service

%postun
%systemd_postun_with_restart tummal.service

%files
%doc examples/tummal.conf
%{_bindir}/tummal
%{python3_sitelib}/tummal/
%{_unitdir}/tummal.service

%changelog
* Fri Dec 18 2026 Tummal Maintainers <devnull@example.com> - %{tummal_version}-%{tummal_release}
- Packaged from git tag
