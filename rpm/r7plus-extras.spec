# Runtime fixes for the aarch64 Sailfish OS userspace on hybris-14.1 (Android 7).
# Build: rpm/dhd/helpers/build_packages.sh -o --build=hybris/r7plus-extras --spec=rpm/r7plus-extras.spec
# Based on nx591j-extras from kopebax/sailfishos-nubia-nx591j (BSD-3-Clause, see LICENSE.kopebax).
Name:       r7plus-extras
Version:    1.0
Release:    1
Summary:    OPPO R7 Plus aarch64 runtime fixes for Sailfish OS
License:    BSD-3-Clause
URL:        https://github.com/kopebax/sailfishos-nubia-nx591j
BuildRequires: gcc

%description
libtlspad + /etc/ld.so.preload: reserves the start of the glibc static TLS
block, which Android 7 bionic code (EGL, Adreno) writes its TLS slots into
on aarch64. Without it lipstick and every Qt app crash once EGL loads.

%package novao
Summary:    Hide VAO entry points from Pure Maps (Adreno VAO workaround)
Requires:   %{name} = %{version}-%{release}

%description novao
libnovao (LD_PRELOAD) hides glBindVertexArray* & co. from MapLibre, and a
Pure Maps launcher using it with QSG_RENDER_LOOP=basic. Only needed if Pure
Maps crashes in the Adreno driver when zooming.

%build
gcc %{optflags} -O2 -shared -fPIC -ftls-model=initial-exec -o libtlspad.so src/tlspad.c
gcc %{optflags} -O2 -shared -fPIC -o libnovao.so src/novao.c -ldl

%install
install -D -m 755 libtlspad.so %{buildroot}%{_libdir}/libtlspad.so
install -d %{buildroot}%{_sysconfdir}
echo %{_libdir}/libtlspad.so > %{buildroot}%{_sysconfdir}/ld.so.preload
install -D -m 755 libnovao.so %{buildroot}%{_libdir}/libnovao.so
install -D -m 755 files/harbour-pure-maps-hybris %{buildroot}%{_libexecdir}/r7plus/harbour-pure-maps-hybris

# Pure Maps comes from Chum: re-point its launcher on every install/update.
%triggerin novao -- harbour-pure-maps
f=%{_datadir}/applications/harbour-pure-maps.desktop
if [ -f $f ]; then
    sed -i -e 's|^Exec=.*harbour-pure-maps$|Exec=%{_libexecdir}/r7plus/harbour-pure-maps-hybris|' \
           -e 's|^X-Nemo-Application-Type=.*|X-Nemo-Application-Type=no-invoker|' $f
fi

%files
%license LICENSE.kopebax
%{_libdir}/libtlspad.so
%config %{_sysconfdir}/ld.so.preload

%files novao
%{_libdir}/libnovao.so
%dir %{_libexecdir}/r7plus
%{_libexecdir}/r7plus/harbour-pure-maps-hybris
