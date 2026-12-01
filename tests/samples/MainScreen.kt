@Composable
fun MainScreen() {
    Column {
        Text("Oops! Etwas ist schiefgelaufen.")
        Text(text = "Keine Verbindung zum Empfänger")
        Button(onClick = {}) { Text("Verbinden") }
        Toast.makeText(context, "Mehr erfahren", Toast.LENGTH_SHORT).show()
    }
}
