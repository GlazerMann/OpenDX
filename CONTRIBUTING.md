Contributing to OpenDX (Digital Archaeology Project)

Welcome, adventurer of digital ruins! Before you dig into the code, please read these rules carefully. They exist to protect both you (the contributor) and this project (the revival of IBM’s OpenDX).

Code of Conduct

Be respectful, constructive, and clear. We’re digging up ancient software together, not starting flame wars.



 Licensing Rules

1. Legacy Files (IBM-Origin Code)

* Any file that originated in the "IBM Open Visualization Data Explorer (OpenDX)" release remains under the "IBM Public License – OpenDX Version 1.0".
* If you modify such a file, your contributions are automatically licensed under IBM’s license, not MIT.
* These files must keep the IBM copyright header.
* Header for modified legacy files:

  /*
   * This file is part of OpenDX.
   * Portions © IBM and others under the IBM Public License - OpenDX Version 1.0.
   * Modifications © 2025 Digital Archaeology Project contributors,
   * licensed under the same IBM Public License.
   */

 2. New Files (Modern Contributions)

* Any entirely new file you create must carry the MIT License.
* Example header for new files:

  /*
   * New source code © 2025 Digital Archaeology Project contributors.
   * Licensed under the MIT License (see LICENSE-MIT.txt).
   */

 3. Do Not Cross the Streams

* Do not copy or move IBM-licensed code into MIT-only files.
* Do not relicense IBM-origin files under MIT.
* If in doubt, assume the file is IBM and label it accordingly.


 Contribution Workflow

1. Fork the repository.
2. Create a branch for your work (`feature/my-new-tool`).
3. Follow coding style:

   * C/C++: match the original OpenDX style when editing IBM code.
   * New code: follow modern conventions (clang-format acceptable).
4. Commit clearly:

   * Separate IBM file patches from MIT new work in separate commits where possible.
   * Write meaningful commit messages.
5. Submit a Pull Request. The maintainers will review for:

   * Technical correctness.
   * License compliance.
   * Build/test passing.


 Documentation & Tests

* Every new feature must include documentation in docs/.
* Add or update tests where possible. Legacy IBM code may lack coverage, but new MIT code must not.

---

 By Submitting a Contribution

You agree that:

* Modifications to IBM-origin files are licensed under the IBM Public License – OpenDX Version 1.0.
* New files are licensed under the MIT License.
* You affirm you have the right to contribute the code.


This way, we honor IBM’s original terms while ensuring modern contributions remain open, clear, and safe.

Python bindings

* Keep py-opendx optional. Document supported interfaces in py-opendx/docs/.
* Preserve third-party notices and update the SWIG sources when changing bindings.
* Separate automated checks in py-opendx/tests/ from interactive demonstrations
  in py-opendx/test/. Use isolated working directories for executive tests.

Legacy source templates

* Before editing the `.X` or `.Z` files in `src/exec/libdx/`, read the
  [legacy source template guide](docs/source-templates.md). Make fixes in
  the hand-maintained inputs, not the generated C files.
