import Foundation

guard CommandLine.arguments.count == 2, CommandLine.arguments[1].hasPrefix("/") else { exit(2) }
let url = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: false)
do {
    var result: NSURL?
    try FileManager.default.trashItem(at: url, resultingItemURL: &result)
    // The launcher discards output. Regression tests use this location to
    // restore their disposable fixture instead of leaving it in the Trash.
    if let result, let path = result.path { print(path) }
} catch {
    exit(1)
}
