if [ -x /opt/homebrew/bin/brew ]; then
	eval "$(/opt/homebrew/bin/brew shellenv)"
elif [ -x /usr/local/bin/brew ]; then
	eval "$(/usr/local/bin/brew shellenv)"
fi

source $HOME/.profile
# >>> spotify-tune:shell >>>
if [ -r '/Users/alirezap/Library/Application Support/spotify-tune/shell/tune.sh' ] && [ "${__SPT_TUNE_LOGIN_SOURCED-}" != 1 ]; then
  __SPT_TUNE_LOGIN_SOURCED=1
  . '/Users/alirezap/Library/Application Support/spotify-tune/shell/tune.sh' login
fi
# <<< spotify-tune:shell <<<
