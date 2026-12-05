# Technical Lead Note

Week 15 converts the manual nginx setup notes into a single Ansible playbook that targets only the [web] inventory group. The play installs the nginx package with the apt module (state: present), ensures the web root exists, copies a simple index.html into /var/www/html, sets ownership to www-data, and makes sure the nginx service is both started and enabled. become is set at the play level because package and service tasks need root.

Verification was done three ways: ansible-playbook --syntax-check, a check-mode dry run, then a real first run captured in reports/first_run.txt. Independent checks with systemctl is-active nginx and curl against localhost confirmed the service was up and serving the page. A second run of the same playbook produced changed=0 in reports/second_run.txt, proving the modules inspect state and leave an already-correct system alone.

Rollback is the reverse of the playbook actions: stop and disable the service, remove the package if desired, and delete the custom index.html. Exact cleanup commands are listed in the README. The inventory is deliberately scoped so the play never touches hosts outside the [web] group.
