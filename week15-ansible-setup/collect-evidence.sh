#!/bin/bash
report="evidence-report.txt"
{
echo "CVNP1601 Week 15 evidence report"
echo "Ran: $(date)"
echo
for f in inventory.ini site.yml files/index.html reports/first_run.txt reports/second_run.txt week15-diagnosis.md tech-lead-note.md troubleshooting-narrative.md README.md
do
  if [ -s "$f" ]; then echo "FOUND  $f"; else echo "MISSING  $f"; fi
done
if [ -s ../README.md ]; then echo "FOUND  README.md (repo root)"; else echo "MISSING  README.md (repo root)"; fi
# Live captures (screenshots or text dumps)
if find . -maxdepth 1 \( -name 'task*.png' -o -name 'Task*.png' -o -name 'Week 15*.png' -o -name '*ansible*.txt' -o -name 'check_mode*.txt' -o -name 'ping*.txt' \) | grep -q .; then
  echo "FOUND  live capture screenshots or text dumps"
else
  echo "MISSING  live capture screenshots or text dumps (recommended)"
fi
echo
echo "Done."
} | tee "$report"
