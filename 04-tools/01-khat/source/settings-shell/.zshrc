# Loaded only in the explicitly requested Khat settings shell.
HISTSIZE=0
SAVEHIST=0
unset HISTFILE
PS1='Khat shell %~ %# '

function khat { "$KHAT_SETTINGS_ENTRY" "$@" }
function _khat_on {
    if [[ "${KHAT_SHELL_DEMO:-}" == 1 ]]; then [[ "$1" != editor ]]; return; fi
    [[ "$(khat settings --get "$1")" == on ]]
}
if [[ "${KHAT_SHELL_DEMO:-}" == 1 ]]; then
    builtin printf '%s\n' 'Reader demo: supported commands open in Khat. Your preferences are unchanged.'
else
    local_defaults="$(khat settings --list)"
    if ! builtin printf '%s\n' "$local_defaults" | command grep -q $'^[^\t]*\ton\tOpen'; then
        builtin printf '%s\n' 'Reader is off. Try COMMAND | khat khan, or exit and run khat settings --shell --demo.'
    fi
    unset local_defaults
fi
function _khat_read {
    local mode=$1
    shift
    local label="${(j: :)${(@q)@}}"
    case $mode in
        auto) khat khan --command "$label";;
        *) khat khan "--$mode" --command "$label";;
    esac
}
# Git requires an executable, so pass the composable launcher as a quoted command.
if _khat_on editor; then
    EDITOR="$ZDOTDIR/khat-editor"
    VISUAL="$EDITOR" GIT_EDITOR="${(q)EDITOR}"
    export EDITOR VISUAL GIT_EDITOR
fi
function git {
    local view=auto sub=$1
    case $sub in
        diff|show) ;;
        log|status) view=$sub;;
        *) command git "$@"; return;;
    esac
    if [[ -t 0 && -t 1 ]] && _khat_on "git-$sub"; then
        local arg native_format=0
        for arg in "${@:2}"; do
            case $arg in
                --) break;;
                --help|-h|--output|--output=*|--ext-diff|--no-patch|--word-diff|--word-diff=*|--word-diff-regex|--word-diff-regex=*|--color-words|--color-words=*) command git "$@"; return;;
                -s) if [[ $sub != status ]]; then command git "$@"; return; fi;;
                --format|--format=*|--pretty|--pretty=*|--oneline|--stat|--numstat|--shortstat|--name-only|--name-status|--raw|--patch|-p|--show-signature|-z|--no-graph|--no-oneline) native_format=1;;
            esac
        done
        local -a rc
        local -a arguments=("$@")
        if [[ $sub == status && $# == 1 ]]; then
            arguments=(status --porcelain=v1 -z --branch)
        elif [[ $sub == status ]]; then
            case " $* " in
              (*' --short '*|*' -s '*|*' --porcelain '*|*' --porcelain=v1 '*) ;;
              (*) command git "$@"; return;;
            esac
        elif [[ $sub == log && $native_format == 0 ]]; then
            arguments=(log --graph --oneline --decorate=short "${@:2}")
        elif [[ $sub == log && $native_format == 1 ]]; then
            case " $* " in
                (*' --oneline '*) ;;
                (*) command git "$@"; return;;
            esac
        fi
        command git --no-pager "$arguments[@]" | _khat_read "$view" git "$@"
        rc=( "${pipestatus[@]}" )
        return $(( rc[1] ? rc[1] : rc[2] ))
    fi
    command git "$@"
}
function gh {
    if [[ -t 0 && -t 1 && $1 == pr && $2 == view && $# -le 3 && $3 != -* ]] && _khat_on pr-view; then
        local -a rc
        command gh "$@" --json number,title,body,author,baseRefName,headRefName,state,isDraft,reviewDecision,latestReviews,changedFiles,additions,deletions,statusCheckRollup,url | KHAT_PR_ACTION=1 _khat_read pr gh "$@"
        rc=( "${pipestatus[@]}" )
        return $(( rc[1] ? rc[1] : rc[2] ))
    fi
    if [[ -t 0 && -t 1 && $1 == pr && $2 == diff ]] && _khat_on pr-diff; then
        local arg
        for arg in "$@"; do
            case $arg in --name-only|-w|--web|--help|-h) command gh "$@"; return;; esac
        done
        local -a rc
        command gh "$@" | _khat_read auto gh "$@"
        rc=( "${pipestatus[@]}" )
        return $(( rc[1] ? rc[1] : rc[2] ))
    fi
    command gh "$@"
}
function printf {
    if [[ -t 0 && -t 1 ]] && _khat_on printf; then
        local -a rc
        builtin printf "$@" | _khat_read auto printf "$@"
        rc=( "${pipestatus[@]}" )
        return $(( rc[1] ? rc[1] : rc[2] ))
    fi
    builtin printf "$@"
}
# Only decorate searches whose output JSON can represent without changing semantics.
function _khat_rg_search {
    local arg need=0 end=0
    for arg in "$@"; do
        if (( need )); then need=0; continue; fi
        (( end )) && continue
        case $arg in
            --) end=1;;
            -e|--regexp|-f|--file|-g|--glob|--iglob|-t|--type|-T|--type-not|-m|--max-count|--max-depth|--sort|--sortr|-E|--encoding)
                need=1;;
            --regexp=*|--file=*|--glob=*|--iglob=*|--type=*|--type-not=*|--max-count=*|--max-depth=*|--sort=*|--sortr=*|--encoding=*|-e?*|-g?*|-t?*|-T?*|-m?*|-f?*|-E?*) ;;
            --ignore-case|--case-sensitive|--smart-case|--fixed-strings|--word-regexp|--line-regexp|--hidden|--no-ignore|--no-ignore-vcs|--follow|--pcre2|--no-unicode|--line-number) ;;
            -) return 1;; # explicit stdin is not an interactive file search
            -[iSFswxunL]) ;;
            -*) return 1;;
        esac
    done
    (( !need && $# > 0 ))
}
function rg {
    if [[ -t 0 && -t 1 ]] && _khat_rg_search "$@" && _khat_on rg; then
        local -a rc
        command rg --json "$@" | _khat_read grep rg "$@"
        rc=( "${pipestatus[@]}" )
        return $(( rc[1] ? rc[1] : rc[2] ))
    fi
    command rg "$@"
}
# Only a read-only find with implicit output, -print, or -print0 changes view.
# Other expressions run unchanged; do not capture -exec, -delete, -fprint, etc.
function _khat_find_paths {
    local arg need=0 expression=0 printed=0
    for arg in "$@"; do
        (( printed )) && return 1
        if (( need )); then need=0; continue; fi
        case $arg in
            -type|-name|-iname|-path|-ipath|-maxdepth|-mindepth|-size|-mtime|-mmin) need=1; expression=1;;
            -print|-print0) printed=1;;
            -*|\!|\(|\)) return 1;;
            *) (( expression )) && return 1;;
        esac
    done
    (( !need && $# > 0 ))
}
function find {
    if [[ -t 0 && -t 1 ]] && _khat_find_paths "$@" && _khat_on find; then
        local -a rc arguments=("$@")
        case ${arguments[-1]} in
            -print) arguments[-1]=-print0;;
            -print0) ;;
            *) arguments+=(-print0);;
        esac
        command find "$arguments[@]" | _khat_read paths find "$@"
        rc=( "${pipestatus[@]}" )
        return $(( rc[1] ? rc[1] : rc[2] ))
    fi
    command find "$@"
}
function tsc {
    if [[ -t 0 && -t 1 && " ${(j: :)@} " == *' --noEmit '* ]] && _khat_on typescript; then
        local -a rc
        command tsc --pretty false "$@" 2>&1 | _khat_read diagnostics tsc "$@"
        rc=( "${pipestatus[@]}" )
        return $(( rc[1] ? rc[1] : rc[2] ))
    fi
    command tsc "$@"
}
