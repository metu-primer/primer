import React, { useState, useEffect } from 'react';
import { Button, Modal, Radio, Input, InputNumber, Tooltip, message, Spin, Drawer } from 'antd';
import { SettingOutlined, QuestionCircleOutlined } from '@ant-design/icons';
import axios from 'axios';
import JSZip from 'jszip';
import { saveAs } from 'file-saver';
import { RadioChangeEvent } from 'antd/es/radio';

const LOCAL_STORAGE_KEY = 'savedUrls';
const SETTINGS_STORAGE_KEY = 'appSettings';
const path_to_backend = "http://127.0.0.1:5000";

function App() {
    const [query, setQuery] = useState('');
    const [modalVisible, setModalVisible] = useState(false);
    const [selectedIndex, setSelectedIndex] = useState<string | null>(null);
    const [url, setUrl] = useState('');
    const [savedUrls, setSavedUrls] = useState<string[]>([]);
    const [imageUrls, setImageUrls] = useState<{ name: string; data: string }[]>([]); // Updated to store image names and data
    const [showImages, setShowImages] = useState(false);
    const [imageCount, setImageCount] = useState<number | null>(1);
    const [loading, setLoading] = useState(false); // Loading state
    const [showHowtoUse, setShowHowtoUse] = useState(false);
    const [tempSettings, setTempSettings] = useState({
        selectedIndex: selectedIndex,
        url: url,
        imageCount: imageCount,
        folderName: 'images', // Default folder name
        downloadPath: '' // Default download path (empty means default download location)
    });

    // Retrieve saved settings from local storage
    useEffect(() => {
        const savedUrlsFromStorage = localStorage.getItem(LOCAL_STORAGE_KEY);
        const savedSettings = localStorage.getItem(SETTINGS_STORAGE_KEY);

        if (savedUrlsFromStorage) {
            const urlsArray = JSON.parse(savedUrlsFromStorage);
            if (urlsArray.length > 0) {
                setUrl(urlsArray[0]); // Retrieve the most recent URL (last saved one)
            }
        }
        if (savedSettings) {
            const { imageCount, selectedIndex, url, folderName, downloadPath } = JSON.parse(savedSettings);
            setTempSettings(prev => ({
                ...prev,
                imageCount: imageCount || 1,
                selectedIndex: selectedIndex || null,
                url: url || '',
                folderName: folderName || 'images',
                downloadPath: downloadPath || ''
            }));
            setImageCount(imageCount || 1);
            setSelectedIndex(selectedIndex || null);
        }
    }, []);

    const handleSaveSettings = () => {
        // Only update main states when save is clicked
        setSelectedIndex(tempSettings.selectedIndex);
        setUrl(tempSettings.url);
        setImageCount(tempSettings.imageCount);

        const settings = {
            imageCount: tempSettings.imageCount,
            selectedIndex: tempSettings.selectedIndex,
            url: tempSettings.url,
            folderName: tempSettings.folderName,
            downloadPath: tempSettings.downloadPath
        };
        localStorage.setItem(SETTINGS_STORAGE_KEY, JSON.stringify(settings));
        setModalVisible(false);
        message.success("Settings saved successfully!");
    }

    const handleQueryChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setQuery(e.target.value);
    };

    const handleSearch = async () => {
        if (!query || !selectedIndex || !url) {
            const missingFields = [];
            if (!query) missingFields.push("query");
            if (!selectedIndex) missingFields.push("index selection");
            if (!url) missingFields.push("URL");

            message.warning(`Please fill in the following fields: ${missingFields.join(", ")}`);
            return;
        }

        const newSavedUrls = [...savedUrls];
        if (!newSavedUrls.includes(url)) {
            newSavedUrls.unshift(url);
            if (newSavedUrls.length > 3) {
                newSavedUrls.pop();
            }
            setSavedUrls(newSavedUrls);
            localStorage.setItem(LOCAL_STORAGE_KEY, JSON.stringify(newSavedUrls));
        }

        const requestData = {
            query: query,
            selectedIndex: selectedIndex,
            url: [url].concat(savedUrls.slice(0, 2)),
            k: imageCount
        };
        console.log(requestData);
        setLoading(true); // Start loading
        try {
            const response = await axios.post(`${path_to_backend}/predict`, requestData);
            const imageList = response.data.images; // Backend returns a list of { name, data }

            // Convert the list of { name, data } to a list of image URLs
            const images = imageList.map((image: { name: string; data: string }) => ({
                name: image.name,
                data: `data:image/jpeg;base64,${image.data}` // Convert base64 data to a URL
            }));
            setImageUrls(images);
            message.success("Images fetched successfully!");
        } catch (error) {
            console.error('Error during the API call:', error);
            message.error("Failed to fetch images. Please try again.");
        } finally {
            setLoading(false); // Stop loading
        }
    };

    const handleDownloadZip = async () => {
        const zip = new JSZip();
        imageUrls.forEach((image, index) => {
            const imgData = image.data.replace(/^data:image\/(png|jpeg|jpg);base64,/, '');
            zip.file(image.name, imgData, { base64: true }); // Use the image name from the backend
        });

        const content = await zip.generateAsync({ type: 'blob' });
        const folderName = tempSettings.folderName || 'images';
        const downloadPath = tempSettings.downloadPath ? `${tempSettings.downloadPath}/${folderName}.zip` : `${folderName}.zip`;
        saveAs(content, downloadPath);
    };

    const showModal = () => {
        // Reset tempSettings to current states when drawer is opened
        setTempSettings({
            selectedIndex: selectedIndex,
            url: url,
            imageCount: imageCount,
            folderName: tempSettings.folderName,
            downloadPath: tempSettings.downloadPath
        });
        setModalVisible(true);
    };

    const handleModalCancel = () => {
        // Reset tempSettings when drawer is closed without saving
        setTempSettings({
            selectedIndex: selectedIndex,
            url: url,
            imageCount: imageCount,
            folderName: tempSettings.folderName,
            downloadPath: tempSettings.downloadPath
        });
        setModalVisible(false);
    };

    const handleIndexChange = (e: RadioChangeEvent) => {
        setTempSettings(prev => ({ ...prev, selectedIndex: e.target.value }));
    };

    const handleUrlChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setTempSettings(prev => ({ ...prev, url: e.target.value }));
    };

    const handleFolderSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
        const files = e.target.files;
        if (files && files.length > 0) {
            const folderPath = files[0].webkitRelativePath.split('/')[0];
            setUrl(folderPath);
        }
    };

    const handleFolderNameChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setTempSettings(prev => ({ ...prev, folderName: e.target.value }));
    };

    const handleDownloadPathChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setTempSettings(prev => ({ ...prev, downloadPath: e.target.value }));
    };

    const handleShowHowtoUse = () => {
        setShowHowtoUse(!showHowtoUse);
    };

    return (
        <div style={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
            <Button
                type="link"
                icon={<QuestionCircleOutlined />}
                onClick={handleShowHowtoUse}
                style={{
                    position: 'absolute',
                    top: '16px',
                    left: '16px',
                    zIndex: 1000,
                }}
            >
                How to Use
            </Button>
            <header style={{ display: 'flex', justifyContent: 'space-between', padding: '16px', marginLeft: "500px" }}>
                <h1 style={{ margin: 0 }}>Image Search with Text Prompt</h1>
                <Button
                    type="link"
                    icon={<SettingOutlined />}
                    onClick={showModal}
                    style={{ marginLeft: 'auto' }}
                >
                    Settings
                </Button>
            </header>

            <Drawer
                title="How To Use"
                placement="left"
                visible={showHowtoUse}
                onClose={handleShowHowtoUse}
                width={400} // Adjust width as needed
            >
                <p style={{ fontSize: '18px' }}>Follow these steps to use the image search feature:</p>
                <ol style={{ fontSize: '16px' }}>
                    <li>Fill the configs from settings button</li>
                    <li>Type the query</li>
                    <li>Click "Search" to fetch images based on your query.</li>
                    <li>View or download the images as needed.</li>
                </ol>
            </Drawer>

            {/* Query Input Section */}
            <div
                style={{
                    display: 'flex',
                    justifyContent: 'center',
                    alignItems: 'center',
                    flexGrow: 1,
                    position: 'relative',
                }}
            >
                <div style={{ textAlign: 'center', marginTop: '-250px' }}>
                    <input
                        type="text"
                        value={query}
                        onChange={handleQueryChange}
                        placeholder="Enter your search query"
                        style={{
                            width: '400px',
                            height: '40px',
                            fontSize: '16px',
                            padding: '8px',
                            borderRadius: '4px',
                            border: '1px solid #ccc',
                        }}
                    />

                    {/* Search Button */}
                    <div style={{ marginTop: '16px' }}>
                        <Tooltip
                            title={
                                !query || !selectedIndex || !url
                                    ? 'Please fill in all required fields: query, index selection, and URL'
                                    : ''
                            }
                        >
                            <Button
                                type="primary"
                                onClick={handleSearch}
                                disabled={!query || !selectedIndex || !url}
                                style={{ width: '150px' }}
                            >
                                {loading ? <Spin /> : 'Search'}
                            </Button>
                        </Tooltip>
                    </div>

                    {/* Loading Spinner */}
                    {loading && (
                        <div style={{ marginTop: '16px' }}>
                            <Spin tip="Fetching images..." />
                        </div>
                    )}

                    {/* Image Results */}
                    {imageUrls.length > 0 && (
                        <div style={{ marginTop: '16px' }}>
                            <Button
                                type="primary"
                                onClick={() => setShowImages(!showImages)}
                                style={{
                                    width: '200px',
                                    marginBottom: '16px',
                                    backgroundColor: 'white',
                                    borderColor: 'blue',
                                    color: 'blue',
                                }}
                            >
                                {showImages
                                    ? 'Hide Images'
                                    : 'Show Returned Images'}
                            </Button>

                            {showImages && (
                                <>
                                    <h3>Generated Images:</h3>
                                    <div
                                        style={{
                                            display: 'flex',
                                            flexWrap: 'wrap',
                                            justifyContent: 'center',
                                        }}
                                    >
                                        {imageUrls
                                            .slice(0, imageCount ?? 1) // Limit the number of images displayed
                                            .map((image, index) => ( // `image` is now an object with `name` and `data`
                                                <img
                                                    key={index}
                                                    src={image.data} // Use `image.data` for the `src` attribute
                                                    alt={`Generated ${index}`}
                                                    style={{
                                                        maxWidth: '150px',
                                                        margin: '10px',
                                                    }}
                                                />
                                            ))}
                                    </div>
                                    <Button
                                        type="primary"
                                        onClick={handleDownloadZip}
                                        style={{
                                            width: '200px',
                                            marginTop: '16px',
                                            backgroundColor: 'white',
                                            borderColor: 'blue',
                                            color: 'blue',
                                        }}
                                    >
                                        Download All as Zip
                                    </Button>
                                </>
                            )}
                        </div>
                    )}
                </div>
            </div>

            <Drawer
                title="Settings"
                placement="right"
                visible={modalVisible}
                onClose={handleModalCancel} // Use onClose to close the Drawer
                width={400} // Adjust width as needed
            >
                <div style={{border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px'}}>
                    <h3>Select Index</h3>
                    <Radio.Group onChange={handleIndexChange} value={tempSettings.selectedIndex}>
                        <Radio value="IndexIVFPQ">IndexIVFPQ</Radio>
                        <Radio value="IndexFlatL2">IndexFlatL2</Radio>
                        <Radio value="IndexIVFFlat">IndexIVFFlat</Radio>
                    </Radio.Group>
                </div>

                <div style={{ border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px' }}>
                    <h3>Number of Images to Display</h3>
                    <InputNumber
                        min={1}
                        value={tempSettings.imageCount}
                        onChange={(value) => setTempSettings(prev => ({ ...prev, imageCount: value }))}
                        style={{ width: '100%' }}
                    />
                </div>

                <div style={{ border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px' }}>
                    <h3>URL Selection</h3>
                    <Input
                        placeholder="Enter URL"
                        value={tempSettings.url}
                        onChange={handleUrlChange}
                        style={{ width: 'calc(100% - 180px)', marginRight: 8 }}
                    />

                    <input
                        id="folderInput"
                        type="file"
                        {...({ webkitdirectory: true } as React.InputHTMLAttributes<HTMLInputElement>)}
                        onChange={handleFolderSelect}
                        style={{ display: 'none' }}
                    />

                    <Button
                        onClick={() => document.getElementById("folderInput")?.click()}
                        style={{ width: '160px' }}
                    >
                        Select Folder
                    </Button>

                    {url && (
                        <div style={{ marginTop: 16 }}>
                            <strong>Selected Folder:</strong> {url}
                        </div>
                    )}
                </div>

                <div style={{ border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px' }}>
                    <h3>Download Folder Name</h3>
                    <Input
                        placeholder="Enter folder name"
                        value={tempSettings.folderName}
                        onChange={handleFolderNameChange}
                        style={{ width: '100%' }}
                    />
                </div>

                <div style={{ border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px' }}>
                    <h3>Download Path</h3>
                    <Input
                        placeholder="Enter download path (optional)"
                        value={tempSettings.downloadPath}
                        onChange={handleDownloadPathChange}
                        style={{ width: '100%' }}
                    />
                </div>

                <div style={{ marginTop: '50px' }}>
                    <Button type="primary" onClick={handleSaveSettings}>
                        Save Settings
                    </Button>
                </div>
            </Drawer>
        </div>
    );
}

export default App;
