The following rules describe core OpenDX and project contributions.
The imported py-opendx sources carry separate notices. See py-opendx/LICENSE
for Randall Hopper’s permission notice. Preserve individual notices, including
those on any redistributed SWIG output and IBM material.


1. The original Open Visualization Data Explorer (OpenDX) source code is
   licensed under the IBM Public License - OpenDX Version 1.0
   (see LICENSE).

2. All new contributions by the Digital Archaeology Project team
   (including build scripts, modernization layers, documentation, and
   any newly authored source files) are licensed under the MIT License
   (see LICENSE-MIT.txt (not yet supplied in this repository)), unless explicitly stated otherwise.

When in doubt: assume legacy code is IBM-licensed, and modernization code is MIT.

License Structure and Applicability

To remove any ambiguity regarding licensing within this repository:

  1. Legacy Code (IBM OpenDX)

* Scope: All files, directories, and components that originate from IBM’s release of Open Visualization Data Explorer (OpenDX).
* License: IBM Public License – OpenDX Version 1.0 (LICENSE).
* Obligations:

  * Must retain IBM’s copyright notice.
  * Must include the IBM license when redistributing code or binaries containing IBM portions.
  * No modification of IBM’s license terms is permitted.

 2. Modern Contributions (Digital Archaeology Project)

* Scope: Any new source code, scripts, documentation, or other materials authored by the Digital Archaeology team or subsequent contributors, unless explicitly marked otherwise.
* License: MIT License (LICENSE-MIT.txt (not yet supplied in this repository)).
* Obligations:

  * Must retain the MIT license text and attribution notices in derivative works.
  * Contributions under MIT are independent of IBM’s license terms and are not “relicensed” legacy code.

 3. Combined Works

* Derivative Builds: Any binary or source distribution containing both IBM-licensed and MIT-licensed code must comply with **both licenses simultaneously**.
* Separation Rule: Modern MIT code may interface with IBM code, but does not alter the original license of IBM components. Users and distributors must preserve both license texts.
* Attribution: Documentation and distribution packages must clearly acknowledge IBM’s original authorship of OpenDX alongside Digital Archaeology contributions.

 4. Contributions from Third Parties

* All third-party contributions to this repository are, by default, accepted under the MIT License for new materials.
* Contributors must not re-submit IBM legacy code under a new license. Any imported legacy code remains subject to IBM’s license.

5. Conflict Resolution

* In the event of any conflict between these layered licenses:

  * IBM’s license governs IBM code.
  * MIT governs new contributions.
* No contributor or maintainer has the authority to retroactively change the licensing of IBM code.



 Disclaimer of Warranty

The software in this repository, including both the IBM-licensed OpenDX code and the MIT-licensed modernization contributions, is provided “AS IS”, without warranty of any kind.
To the maximum extent permitted by applicable law, the maintainers and contributors disclaim all warranties and conditions, whether express, implied, or statutory, including but not limited to:

* Title and non-infringement,
* Merchantability,
* Fitness for a particular purpose,
* Accuracy, reliability, or availability of the software.

Recipients are solely responsible for determining the appropriateness of using, modifying, or distributing this software, and assume all risks associated with such use.

 Limitation of Liability

In no event shall the maintainers, contributors, or IBM be liable for any damages whatsoever, including but not limited to:

* Direct, indirect, incidental, special, exemplary, or consequential damages,
* Loss of goodwill, work stoppage, data loss, or computer failure,
* Business interruption, lost profits, or other commercial damages or losses,
  arising out of or in connection with the use, reproduction, or distribution of the software, even if advised of the possibility of such damages.

 Governing Law

This repository follows the governing law specified by the IBM Public License for legacy code (State of New York, United States of America). For new MIT-licensed contributions, governing law shall be interpreted under the jurisdiction of the contributor unless otherwise specified.

