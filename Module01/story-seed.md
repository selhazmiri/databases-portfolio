# Module 1 Story Seed

Kai Lehmann, plant manager at Wittkamp Zerspanung GmbH in Gütersloh, needs to
know whether CNC machine vibration is approaching an alarm threshold before
it disrupts production. His first decision is whether to schedule maintenance
for a machine, beginning with the query: “How many readings exceeded
2.0 mm/s, and what was the peak vibration for each machine?” The initial data
comes from a reproducible Python telemetry generator that samples three CNC
machines every three seconds. The constraint is that the shop needs a useful
local dashboard without paying for or operating a cloud database service that
the current single-site workload does not require.
