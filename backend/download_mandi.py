from huggingface_hub import hf_hub_download

print("Downloading historical mandi dataset...")
path = hf_hub_download(
    repo_id="DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026",
    repo_type="dataset",
    filename="",
)
print("Downloaded:", path)
