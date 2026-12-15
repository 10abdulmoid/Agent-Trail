# Some Websites or Apps Not Loading

If the internet works but some websites or apps do not load, the problem is often with DNS (the system that turns website names into addresses) or with the device.

## Step 1: Check whether it is just one website

Try the website on another device and on mobile data. If it fails everywhere, the website itself may be down.

## Step 2: Clear your device's DNS cache

- **Windows:** open Command Prompt and run `ipconfig /flushdns`
- **macOS:** open Terminal and run `sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder`
- **Android / iPhone:** turn airplane mode on for 10 seconds, then off
- **Browser:** clear the browser cache, or try a private window

## Step 3: Restart the router

Switch it off, wait 30 seconds, and switch it back on. Wait about 3 minutes.

## Step 4: Check the DNS setting

By default, your router gets Quillfeather's DNS servers automatically. You can set different DNS servers on your own devices if you prefer, but Quillfeather support can only troubleshoot problems when the default DNS is in use.

## Step 5: Check for blocks

- Parental controls set on the router admin page (http://192.168.1.1) under **Security > Parental controls** can block websites.
- Websites blocked under Government of India orders cannot be unblocked by Quillfeather.

## Still not working?

Raise a ticket in the app or call 1800-555-0142. Tell us the website address, the error message and the time it happened.
