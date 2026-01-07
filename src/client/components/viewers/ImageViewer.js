export class ImageViewer {
    static getHtml() {
        return `
            <img id="imageViewer" style="max-width: 100%; max-height: 100%;"></img>
            <div style="margin-top: 20px;">
                <button id="zoomInButton" class="audio-btn"> + </button>
                <button id="zoomOutButton" class="audio-btn"> - </button>
            </div>
        `
    }
    static init(root, url) {
        const image = root.querySelector('#imageViewer');
        image.src = url;
    }
}
