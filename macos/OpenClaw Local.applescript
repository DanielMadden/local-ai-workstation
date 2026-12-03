property launcherPath : "__OPENCLAW_LAUNCHER__"

on launchOpenClaw()
	try
		do shell script quoted form of launcherPath & " launch"
		display notification "The local agent workspace is ready." with title "OpenClaw Local"
	on error errorMessage number errorNumber
		display dialog "OpenClaw Local could not start." & return & return & errorMessage buttons {"OK"} default button "OK" with icon stop
	end try
end launchOpenClaw

on run
	launchOpenClaw()
	quit
end run

on reopen
	launchOpenClaw()
	quit
end reopen
