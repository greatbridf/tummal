# Configuration

Each block in `tummal.conf` starts with `iface <type> <name>`, followed by indented `<option> <value...>` directives. Blank lines and `#` comments are ignored.

See [examples/tummal.conf](../examples/tummal.conf):

```text
iface lo lo
	addr 2.2.2.1/24

iface gre gre1
	local 1.1.1.1
	remote 1.1.1.2
	addr 2.2.2.1/32 peer 2.2.2.2
	multicast on
```

## Supported interface types

### `lo` (loopback)

Checks currently assigned addresses with `ip addr show dev <name>` (normalized via `ipaddress.ip_interface`) and skips `ip addr add` for addresses that are already present.

- `addr <args...>` (required, repeatable): arguments passed to `ip addr add <args...> dev <name>`.

### `gre` (GRE tunnel)

Existing interfaces with the same name are deleted and recreated on apply.

- `local <addr>` (required): tunnel local underlay address.
- `remote <addr>` (required): tunnel remote underlay address.
- `addr <args...>` (optional, repeatable): addresses assigned after the link is brought up (e.g. `2.2.2.1/32 peer 2.2.2.2`).
- `ttl <value>` (optional): GRE TTL passed to `ip link add`.
- `key <value>` (optional): GRE key passed to `ip link add`.
- `mtu <value>` (optional): interface MTU set via `ip link set`.
- `multicast <on|off>` (optional): explicitly set the multicast flag on the tunnel interface; left unchanged if omitted.
