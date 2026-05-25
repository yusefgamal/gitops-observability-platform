# Incident: Orders API Latency Spike

## Summary

The Orders API experienced elevated p95 latency after the `/simulate-latency` endpoint was triggered repeatedly. The incident was detected by the `OrdersApiHighLatency` Prometheus alert.

## Impact

- Service: `orders-api`
- User impact: Slow responses from API endpoints
- Severity: SEV-3
- Duration: 15 minutes in the simulated scenario

## Detection

Prometheus alert:

```text
OrdersApiHighLatency
```

Grafana evidence:

- Request rate remained stable
- p95 latency rose above 1 second
- Error rate stayed near zero

## Timeline

```text
10:00 - Latency simulation started
10:05 - Prometheus alert fired
10:07 - Grafana dashboard reviewed
10:10 - Slow endpoint identified from logs and metrics
10:15 - Simulation stopped and latency recovered
```

## Root Cause

The `/simulate-latency` endpoint intentionally slept before responding. This increased request duration and pushed p95 latency above the alert threshold.

## Resolution

Stopped calling the latency simulation endpoint and confirmed recovery in Grafana.

## Prevention

- Keep latency SLO alerts enabled
- Add route-level latency panels
- Add rate limiting for expensive endpoints
- Add tracing if the service grows beyond a single API
