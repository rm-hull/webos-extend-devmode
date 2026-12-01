# How to obtain your LG webOS Developer Mode session token

This guide walks through getting the `sessionToken` value used by LG's Developer Mode renewal endpoints, starting from nothing. You will:

1. Create an LG developer account
2. Install Node.js and the webOS CLI
3. Enable Developer Mode on the TV
4. Register the TV with the CLI and download its SSH key
5. SSH into the TV and read the token
6. Verify the token works

Everything here is community-documented rather than officially supported by LG, and menu labels on the TV can differ slightly between webOS versions.

---

## 0. What you need before starting

- An LG webOS TV connected to the same network as your computer
- A computer running Windows, macOS or Linux
- An email address for the LG developer account
- A terminal (Terminal on macOS/Linux, PowerShell or Windows Terminal on Windows)
- An SSH client. Check that one is installed:

  ```
  ssh -V
  ```

  macOS, Linux and current Windows 10/11 include OpenSSH by default.

---

## 1. Create an LG developer account

1. Go to <https://webostv.developer.lge.com>
2. Use **Sign Up** (top right) to create an account, then confirm your email address.
3. Log in once on the website to make sure the account works.

LG's general developer portal is <https://developer.lge.com>.

> **Important: one account per TV.** If you sign the same account in on several TVs, only the most recently signed-in TV keeps a valid session, and the older TV's token stops working. If you have more than one TV, create a separate developer account for each.

---

## 2. Install Node.js and the webOS CLI

### 2.1 Install Node.js

1. Download the current **LTS** version from <https://nodejs.org> and install it.
2. Open a **new** terminal window and check it worked:

   ```
   node --version
   npm --version
   ```

   Both commands should print a version number.

### 2.2 Install the webOS CLI

```
npm install -g @webos-tools/cli
```

If you get a permissions error on macOS/Linux, either prefix the command with `sudo`, or configure npm to use a user-owned global directory (see <https://docs.npmjs.com/resolving-eacces-permissions-errors-when-installing-packages-globally>).

Verify the install:

```
ares-setup-device --version
```

If the command is not found, close and reopen your terminal. If it still isn't found, your npm global bin directory is not on your `PATH`. Find it with `npm config get prefix` and add its `bin` folder (on Windows, the prefix folder itself) to `PATH`.

---

## 3. Enable Developer Mode on the TV

1. Connect the TV to your network (Wi-Fi or Ethernet).
2. On the TV, open the **LG Content Store** and install the **Developer Mode** app. Search for "Developer Mode" if you cannot find it.
3. Open the **Developer Mode** app.
4. Sign in with the LG developer account from step 1, using the on-screen prompts.
5. Turn **Dev Mode Status** to **ON**. The TV will restart.
6. After the restart, open the Developer Mode app again.
7. Turn **Key Server** to **ON**.
8. Note the following values shown on screen. You will need them next:
   - **The TV's IP address**
   - **The passphrase** (shown while the Key Server is on)
   - **Remaining session time**

If the IP address isn't shown, find it under the TV's network settings (typically *All Settings → Network → your connection → Advanced*), or in your router's device list.

> Leave the Key Server **ON** until step 4.3 has finished downloading the key. You can turn it off afterwards.

---

## 4. Register the TV with the CLI and download its key

In your computer's terminal, replace `192.168.1.50` with your TV's IP address, and `mytv` with any name you like:

### 4.1 Add the device

```
ares-setup-device --add mytv -i "host=192.168.1.50" -i "port=9922" -i "username=prisoner"
```

Confirm it was added:

```
ares-setup-device --list
```

### 4.2 Check the TV is reachable

```
ping 192.168.1.50
```

If this fails, check the TV and computer are on the same network or VLAN.

### 4.3 Download the SSH key

```
ares-novacom --device mytv --getkey
```

When prompted, enter the **passphrase** displayed in the Developer Mode app on the TV (step 3.8).

This saves a private key into your SSH folder, named after the device with `_webos` appended:

| OS | Key location |
| --- | --- |
| macOS / Linux | `~/.ssh/mytv_webos` |
| Windows | `C:\Users\<you>\.ssh\mytv_webos` |

On macOS/Linux, make sure the key has strict permissions, or SSH will refuse to use it:

```
chmod 600 ~/.ssh/mytv_webos
```

---

## 5. SSH into the TV and read the token

### 5.1 Connect

Modern OpenSSH versions disable the `ssh-rsa` algorithm that the TV offers, which causes this error:

```
Unable to negotiate with <ip> port 9922: no matching host key type found. Their offer: ssh-rsa
```

Re-enable it for this connection only:

```
ssh -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa prisoner@192.168.1.50 -p 9922 -i ~/.ssh/mytv_webos "/bin/sh -i"
```

On Windows PowerShell, use the Windows path for the key:

```
ssh -o HostKeyAlgorithms=+ssh-rsa -o PubkeyAcceptedAlgorithms=+ssh-rsa prisoner@192.168.1.50 -p 9922 -i $env:USERPROFILE\.ssh\mytv_webos "/bin/sh -i"
```

If your OpenSSH is older than 8.5 and rejects `PubkeyAcceptedAlgorithms`, use `PubkeyAcceptedKeyTypes` instead.

When asked for the key's passphrase, enter the **same passphrase** shown in the Developer Mode app. A warning about the terminal or "no tty" can be ignored.

**Optional:** to avoid typing the options each time, add this to `~/.ssh/config` (Windows: `C:\Users\<you>\.ssh\config`). It only applies to this host, so it does not weaken SSH elsewhere:

```
Host mytv
    HostName 192.168.1.50
    Port 9922
    User prisoner
    IdentityFile ~/.ssh/mytv_webos
    HostKeyAlgorithms +ssh-rsa
    PubkeyAcceptedAlgorithms +ssh-rsa
```

Then connect with `ssh mytv "/bin/sh -i"`.

### 5.2 Read the token

Once you have a shell prompt on the TV, run:

```
cat /var/luna/preferences/devmode_enabled
```

The output is your **session token**. Copy it. Then leave the TV's shell:

```
exit
```

> Do not use `luna-send` on a stock TV. It returns `Permission denied` for the Developer Mode account. You don't need it for reading the token.

---

## 6. Verify the token

From your computer (not the TV), check the remaining session time:

```
curl "https://developer.lge.com/secure/CheckDevModeSession.dev?sessionToken=YOUR_TOKEN"
```

A working token returns JSON like this, where `errorMsg` holds the remaining time as `hours:minutes:seconds`:

```json
{"result":"success","errorCode":"200","errorMsg":"998:12:41"}
```

To extend the session back to the maximum (about 999 hours), call the reset endpoint:

```
curl "https://developer.lge.com/secure/ResetDevModeSession.dev?sessionToken=YOUR_TOKEN"
```

Then run the check again. The remaining time should be back near `999:59:59`.

---

## Troubleshooting

| Symptom | Likely cause and fix |
| --- | --- |
| `ares-*` command not found | Open a new terminal; make sure npm's global bin folder is on `PATH` |
| `ares-novacom --getkey` fails | Key Server is off on the TV, or the passphrase is wrong; check the Developer Mode app |
| `no matching host key type found` | Add the `ssh-rsa` options shown in step 5.1 |
| `UNPROTECTED PRIVATE KEY FILE` | Run `chmod 600` on the key file |
| `Permission denied (publickey)` | Wrong key path, wrong passphrase, or the Key Server was turned off before the key was downloaded; repeat step 4.3 |
| Connection timed out | TV is off or on a different network; confirm the IP and ping it |
| `devmode_enabled` is empty or missing | Developer Mode isn't ON, or the session expired; re-enable it in the app and reconnect |
| Check endpoint returns an error | The token is invalid. Signing in on another TV with the same account, or re-signing in on this TV, can replace it; read it again |
| Session expired entirely | An expired session can't be extended; turn Developer Mode back on in the TV app and read the new token |

---

## Security notes

- The session token works like a password for your Developer Mode session. Do not paste it into public repositories, issues or chat logs.
- Store it in an environment variable or `.env` file that is excluded from version control.
- The SSH private key in `~/.ssh` is also sensitive; don't share it.
- If the token leaks, signing in to the Developer Mode app again should generate a new one; read it again with step 5.2.
