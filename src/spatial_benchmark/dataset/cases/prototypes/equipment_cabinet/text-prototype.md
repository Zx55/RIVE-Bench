# Equipment cabinet cable reach

This prototype combines the device identity evidence of archived case 005 and the cable correspondence of archived case 029. The task recovers one hidden output jack, then tests straight reach from that jack to each socket. The separate extension lead is shown pulled straight alongside the sockets at the same scale.

| View | Visible evidence | Ambiguity without the view |
| --- | --- | --- |
| 1, cabinet front | Orange status lenses and the vent orientation identify the target module. The asymmetric brass fastener groups define the cabinet ends. | Either of two front modules could be the target. |
| 2, rear patch bay | The same fastener groups register the opposite face. Separate hoses at a raised crossing link the three module positions to panel jacks. | A straight harness and a crossed harness are both feasible behind the closed front. |
| 3, rear service deck | The jack groups and the same fasteners fix the orientation. The sockets and lead share one scale. | A longer lead changes which sockets can be reached. |

The primary harness exchanges the two neighboring jack positions. The cable crossover uses one elevated span, with continuity visible on both sides of the lower passage. The independent controls exchange the two front vent grilles, substitute a straight harness, and change only the service lead length. Each changes the answer while preserving the other two generated views byte for byte.

The first visual prototype is a simplified RGB survey. Review the crossed hoses and opposite-facing frame with image-only readers before creating a realistic scene. This prototype uses exact plan geometry for its development labels and does not carry a photographic source certificate.

## Reproduce

```bash
.venv/bin/python -m spatial_benchmark.dataset.cases.prototypes.equipment_cabinet.prototype work_dirs/runs/benchmark-100/revision/prototypes/equipment-cabinet
```

Use a fresh output directory. Each scenario writes an original-only packet. The separate geometry receipt records the answer, distances, and which view changed.
