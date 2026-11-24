# splent_feature_lab_groups

What a workgroup (splent_feature_workgroups) shares with its people's lab
sessions (splent_feature_lab_sessions): folders of data, read only.

On a group's page an administrator shares a folder: its path on the machines
(inside `LAB_GROUPS_ROOTS`, default `/datos,/warehouse/datos`), the name it
takes in `~/groups`, and which machines have it. Then:

- every session of someone in the group has it as `~/groups/<name>`, read
  only, on a machine that has it;
- their bookings go to a machine that has it when there is room
  (reservations' `register_node_preference`);
- the group's page says what the group shares.

Each machine's agent checks the path again against its own
`SPARK_SESSIONS_SHARED_ROOTS` (in `/etc/spark-sessions.env`) and mounts
nothing outside it: set it there (say `SPARK_SESSIONS_SHARED_ROOTS=/datos`)
for the folders to appear.
