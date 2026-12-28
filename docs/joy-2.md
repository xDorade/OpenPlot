# Joy 2 field notes

One Cricut Joy 2 (JCTR301) was observed on an Apple Silicon Mac with macOS 27.0.1 and Python 3.14.11. These measurements came from earlier development builds. They are not a compatibility guarantee for other units or firmware revisions.

## What worked

- Device discovery and Bluetooth Low Energy service enumeration completed successfully. Two services exposed 14 characteristics. Eight were under Device Information, six under a vendor service.
- Three consecutive short connections succeeded in each of builds 0.2 and 0.3. Connection times were 302, 186 and 183 ms, then 198, 187 and 637 ms.
- The reported strings were RN4678 (model), 5056_SPP (hardware), 2235017 (firmware) and 16.1 (software). These may describe the radio module. The main controller firmware remains unconfirmed.
- Three characteristic identifiers match the transmit, receive and control entries in the [Microchip Transparent UART profile](https://onlinedocs.microchip.com/oxy/GUID-59ABF0DA-2B1A-4E22-B7E7-A99CDF34CC6C-en-US-3/GUID-4346AC32-EFE5-4C3D-9D47-59BDC6EF7B7C.html). A profile match does not establish a command protocol.
- A physical cut was reported using Design Space. OpenPlot has only simulated tool motion.

## Longer connections

Elapsed seconds from the completion of the BLE connection call. The first column includes the initial information reads. Each row represents one session.

| Build | Information ready | Manufacturer read 1 | Read 2 | Disconnect observed |
| --- | ---: | ---: | ---: | ---: |
| 0.6 | 0.29 | 10.34 | 20.40 | 30.44 |
| 0.7 | 0.32 | 10.37 | 20.42 | 30.44 |

The repeated reads did not prevent disconnection. Both builds used similar monitoring code. Two observations cannot distinguish a device timeout, host behavior or a scheduling effect. They establish neither authentication requirements nor encryption status.

## Reproduce the observation

Close other plotter applications. Choose **Scan for devices**, select your own cutter and click **Connect and monitor**. Wait up to 90 seconds. Disconnect if still connected. Save the log before reconnecting. The three-connection test is separate. Share only redacted timings and version information.

## Integration boundary

On one installation of Design Space 10.16.114, package metadata declared a URL scheme. The local scripting dictionary check returned no dictionary. No public job submission specification was found in the inspected plugin folders. These results do not rule out a partner interface. See the [manufacturer guide](https://help.cricut.com/hc/en-us/articles/36545520180887-Cricut-Joy-2-Quick-Start-Guide) for the supported workflow.
