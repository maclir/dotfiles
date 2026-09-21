if [ -x /opt/homebrew/bin/brew ]; then
	export HOMEBREW_PREFIX=/opt/homebrew
elif [ -x /usr/local/bin/brew ]; then
	export HOMEBREW_PREFIX=/usr/local
fi
export PATH="$HOMEBREW_PREFIX/opt/python/libexec/bin:$HOMEBREW_PREFIX/bin:$HOMEBREW_PREFIX/sbin:$PATH"

if [ -d "$HOMEBREW_PREFIX/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home" ]; then
	export JAVA_HOME="$HOMEBREW_PREFIX/opt/openjdk@21/libexec/openjdk.jdk/Contents/Home"
	export PATH="$JAVA_HOME/bin:$PATH"
fi

[ -f ~/.env.sh ] && . ~/.env.sh

# Non-interactive tools need a stable Node path without sourcing slow NVM code.
export NVM_DIR="$HOME/.nvm"
export NVM_SYMLINK_CURRENT=true
export PATH="$NVM_DIR/current/bin:$PATH"

export ANDROID_LINT_INCLUDE_LDPI="true"
export LC_ALL=en_US.UTF-8
export LANG=en_US.UTF-8

#Go
export GOPATH=$HOME/go-workspace
export PATH=$PATH:$GOPATH/bin
export PATH=$PATH:$GOROOT/bin
export GO111MODULE=on

#FZF
export FZF_DEFAULT_COMMAND='fd --type f --hidden --follow --exclude .git'

# Don't save duplicates in bash history
export HISTCONTROL=erasedups

# Add ssh agents
if [ -z "$SSH_AUTH_SOCK" ] ; then
	eval `ssh-agent -s`
	ssh-add -K
fi

# Aliases
login_application() {
	adb shell input keyboard text "${1}" && adb shell input keyevent 61 && adb shell input text "${2}" && adb shell input keyevent 66
}
alias flogin=login_application

take_adb_screenshot() {
	adb shell screencap -p /sdcard/${1}.png
	adb pull /sdcard/${1}.png ~/Desktop/adb-screenshots/${1}.png
	adb shell rm /sdcard/${1}.png
}
alias adb_screenshot=take_adb_screenshot

watch_command() {
	fswatch -o . | xargs -n1 -I % sh -c "
	echo \"----\"
	$@
	if [ $? != 0 ]
	then
		echo \"Success :)\"
	else
		echo \"Failed :'(\"
	fi
	"
}
alias follow=watch_command

ghq-cd () {
    if [ -n "$1" ]; then
        dir="$(ghq list --full-path --exact "$1")"
        if [ -z "$dir" ]; then
            echo "no directroies found for '$1'"
            return 1
        fi
        cd "$dir"
        return
    fi
    echo 'usage: ghq-cd $repo'
    return 1
}
