namespace FirstApp;

public partial class MainPage : ContentPage
{
	int count = 0;

	public MainPage()
	{
		InitializeComponent();
	}

	private void OnCounterClicked(object sender, EventArgs e)
	{
		count++;

		if (count == 1)
			CounterBtn.Text = $"Pressed {count} time";
		else
			CounterBtn.Text = $"Pressed {count} times";

		SemanticScreenReader.Announce(CounterBtn.Text);
	}
}

