document.addEventListener('DOMContentLoaded', function() {
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    const captureBtn = document.getElementById('capture-btn');
    const retryBtn = document.getElementById('retry-btn');
    const resultsDiv = document.getElementById('results');
    const emotionResult = document.getElementById('emotion-result');
    const processedImage = document.getElementById('processed-image');
    const playlistLink = document.getElementById('playlist-link');
    
    // Access webcam
    if(navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ video: true })
            .then(function(stream) {
                video.srcObject = stream;
            })
            .catch(function(error) {
                console.error("Webcam access error:", error);
                alert("Could not access the webcam. Please ensure you've granted permission.");
            });
    }
    
    // Capture button click handler
    captureBtn.addEventListener('click', function() {
        // Draw video frame to canvas
        canvas.getContext('2d').drawImage(video, 0, 0, 640, 480);
        
        // Hide video, show canvas
        video.style.display = 'none';
        canvas.style.display = 'block';
        
        // Convert canvas to blob and send to server
        canvas.toBlob(function(blob) {
            const formData = new FormData();
            formData.append('image', blob, 'face.jpg');
            
            fetch('/detect', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if(data.error) {
                    alert(data.error);
                    resetCamera();
                    return;
                }
                
                // Show results
                emotionResult.textContent = data.emotion;
                processedImage.src = 'data:image/jpeg;base64,' + data.processed_image;
                playlistLink.href = data.playlist_url;
                
                // Update UI
                resultsDiv.style.display = 'block';
                captureBtn.style.display = 'none';
                retryBtn.style.display = 'inline-block';
            })
            .catch(error => {
                console.error("Error:", error);
                alert("An error occurred during emotion detection.");
                resetCamera();
            });
        }, 'image/jpeg', 0.95);
    });
    
    // Retry button click handler
    retryBtn.addEventListener('click', resetCamera);
    
    // Reset camera function
    function resetCamera() {
        video.style.display = 'block';
        canvas.style.display = 'none';
        resultsDiv.style.display = 'none';
        captureBtn.style.display = 'inline-block';
        retryBtn.style.display = 'none';
    }
});