Widget build(BuildContext context) {
  return Column(children: [
    Text('Discover your traffic lights'),
    ElevatedButton(onPressed: start, child: Text('Start scan')),
    AppBar(title: Text('Map')),
  ]);
}
