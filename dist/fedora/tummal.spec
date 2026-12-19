Name:           tummal
Version:        %{tummal_version}
Release:        %{tummal_release}%{?dist}
Summary:        Simple declarative tunnel configurator

License:        MIT
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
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
install -d %{buildroot}%{_datadir}/tummal/tummal
cp -a tummal/. %{buildroot}%{_datadir}/tummal/tummal/
install -D -m 0644 misc/tummal.service %{buildroot}%{_unitdir}/tummal.service
install -D -m 0644 man/tummal.8 %{buildroot}%{_mandir}/man8/tummal.8
install -D -m 0644 man/tummal.conf.5 %{buildroot}%{_mandir}/man5/tummal.conf.5

%post
%systemd_post tummal.service

%preun
%systemd_preun tummal.service

%postun
%systemd_postun_with_restart tummal.service

%files
%doc examples/tummal.conf
%{_bindir}/tummal
%{_datadir}/tummal/
%{_unitdir}/tummal.service
%{_mandir}/man8/tummal.8*
%{_mandir}/man5/tummal.conf.5*

%changelog
* Fri Dec 18 2026 Tummal Maintainers <devnull@example.com> - %{tummal_version}-%{tummal_release}
- Packaged from git tag
