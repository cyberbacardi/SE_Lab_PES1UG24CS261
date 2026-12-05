# Reflection

The handout does not print the four reflection questions, so these are the standard ones for this lab.

**1. Which tool did you find most useful, and why?**
Bandit gave the highest-value result: it flagged the SQL injection in `registerPet`, which is the only issue that could cause real damage. Pylint found the most issues overall (mutable default, global, naming, docstrings) and drove the structural clean-up. Flake8 was quickest to act on because its messages are mechanical.

**2. Did any tool report issues you disagreed with, or false positives?**
Bandit's B311 on `random` is low severity and arguably noise for a toy shelter, since adoption codes are not secrets. I still switched to `secrets` because it costs nothing and codes are used to identify an adoption. Pylint's `too-few-public-methods` style warnings would be a false positive for small helper classes in other code.

**3. How would you use static analysis in a real workflow?**
Run Flake8 and Pylint in a pre-commit hook and in CI, with Bandit as a separate security gate that fails the build on medium/high findings. Findings that are deliberately accepted get an inline suppression with a reason, so the reports stay at zero and new problems stand out.

**4. What did you learn about the code and about yourself as a programmer?**
Several "style" warnings pointed at real bugs: the bare `except` hid a `TypeError` when there was no available pet, and the mutable default silently shared state between calls. Tests cannot easily catch the SQL injection; a scanner did in seconds. Static analysis does not prove the program is correct, but it is a cheap first reviewer.
