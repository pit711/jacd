import SwiftUI
// How it works: this comment is not copy
struct ContentView: View {
    var body: some View {
        VStack {
            Text("Welcome to the app")
            Text("Receiver connected over Bluetooth")
            Button("Let's go") { start() }
            Button("Flash firmware") { flash() }
            Text("status_connected")
        }
        .navigationTitle("Built for you. Made to last.")
    }
}
