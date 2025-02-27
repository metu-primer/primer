import React, { useState, useEffect } from 'react';
import { Button, Radio, Input, InputNumber, Tooltip, message, Spin, Drawer, Modal, Slider } from 'antd';
import { SettingOutlined, QuestionCircleOutlined } from '@ant-design/icons';
import axios from 'axios';
import JSZip from 'jszip';
import { saveAs } from 'file-saver';
import { RadioChangeEvent } from 'antd/es/radio';
import { InfoCircleOutlined } from '@ant-design/icons';
const LOCAL_STORAGE_KEY = 'savedUrls';
const SETTINGS_STORAGE_KEY = 'appSettings';
const path_to_backend = "http://127.0.0.1:5000";

function App() {
    const [query, setQuery] = useState('');
    const [modalVisible, setModalVisible] = useState(false);
    const [selectedIndex, setSelectedIndex] = useState<string | null>(null);
    const [url, setUrl] = useState('');
    const [savedUrls, setSavedUrls] = useState<string[]>([]);
    const [imageUrls, setImageUrls] = useState<{ name: string; data: string }[]>([]);
    const [showImages, setShowImages] = useState(false);
    const [k, setk] = useState<number | null>(1);
    const [loading, setLoading] = useState(false);
    const [showHowtoUse, setShowHowtoUse] = useState(false);
    const [threshold, setThreshold] = useState<number | null>(0);
    const [suggestedQuery, setSuggestedQuery] = useState<string | null>(null);
    const [selectedDevice, setSelectedDevice] = useState('cpu');
    const [openModal, setOpenModal] = useState(false);


    const [tempSettings, setTempSettings] = useState({
        selectedIndex: selectedIndex,
        url: url,
        k: k,
        threshold: threshold,
        selectedDevice: selectedDevice,
        savedUrls: savedUrls,
        folderName: 'images',
    });

    useEffect(() => {
        const fetchSettings = async () => {
            try {
                const response = await fetch(`${path_to_backend}/settings`);
                if (!response.ok) {
                    throw new Error('Failed to fetch settings');
                }
                const data = await response.json();

                setTempSettings(prev => ({
                    ...prev,
                    k: data.k || 0,  // Mapping "k" to "k"
                    selectedIndex: data.selectedIndex || null,
                    url: data.url || '',
                    threshold: data.threshold || 0,
                    selectedDevice: data.selectedDevice || '',
                    folderName: prev.folderName,  // Keeping the default folderName as before
                    //recentPaths: data.recent_paths || [],  // Handling recent_paths if needed
                }));
                setUrl(data.url);
                setSavedUrls(Array.isArray(data.recent_paths) ? data.recent_paths : []);
                setk(data.k || 1);
                setSelectedIndex(data.selectedIndex || null);
                setThreshold(data.threshold || 0);
                setSelectedDevice(data.selectedDevice || '');
            } catch (error) {
                console.error('Error fetching settings:', error);
            }
        };

        fetchSettings();
    }, []);

    const handleSaveSettings = async () => {
        setSelectedIndex(tempSettings.selectedIndex);
        setUrl(tempSettings.url);
        setk(tempSettings.k);
        setThreshold(tempSettings.threshold);
        setSelectedDevice(tempSettings.selectedDevice);

        const settings = {
            k: tempSettings.k,
            selectedIndex: tempSettings.selectedIndex,
            url: tempSettings.url,
            threshold: tempSettings.threshold,
            selectedDevice: tempSettings.selectedDevice,
            savedUrls: tempSettings.savedUrls,
        };

        try {
            // Call backend to save the settings
            const response = await fetch(`${path_to_backend}/settings`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(settings),
            });

            if (!response.ok) {
                throw new Error('Failed to save settings');
            }

            const result = await response.json();
            // Handle success, you can check result.message if needed
            setModalVisible(false);
            message.success(result.message || "Settings saved successfully!");
        } catch (error) {
            // Handle errors
            message.error("Error saving settings.");
        }
    };

    const handleSelectFolder = () => {
        setOpenModal(true);
    };

    const handleUrlSelect = (selectedUrl: React.SetStateAction<string> ) => {
        setUrl(selectedUrl); // Update the selected URL state
        setOpenModal(false);  // Close the modal
    };


    const handleQueryChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setQuery(e.target.value);
    };

    const handleSearch = async (newQuery?: string) => {

        if (!query || !selectedIndex || !url) {
            const missingFields = [];
            if (!query) missingFields.push("query");
            if (!selectedIndex) missingFields.push("index selection");
            if (!url) missingFields.push("URL");
            if (!threshold) missingFields.push("threshold");

            message.warning(`Please fill in the following fields: ${missingFields.join(", ")}`);
            return;
        }

        const newSavedUrls = Array.isArray(savedUrls) ? [...savedUrls] : [];
        if (!newSavedUrls.includes(url)) {
            newSavedUrls.unshift(url);
            if (newSavedUrls.length > 3) {
                newSavedUrls.pop();
            }
            setSavedUrls(newSavedUrls);
            localStorage.setItem(LOCAL_STORAGE_KEY, JSON.stringify(newSavedUrls));
        }

        const requestData = {
            query: newQuery, // Use the current query state
            selectedIndex: selectedIndex,
            url: [url].concat(savedUrls.slice(0, 2)),
            threshold: threshold,
            selectedDevice: selectedDevice,
            k: k
        };
        setLoading(true);
        setSuggestedQuery(null);
        try {
            const response = await axios.post(`${path_to_backend}/predict`, requestData);
            const imageList = response.data.images;

            const images = imageList.map((image: { name: string; data: string }) => ({
                name: image.name,
                data: `data:image/jpeg;base64,${image.data}`
            }));
            setImageUrls(images);
            if (newQuery !== response.data.query) {
                setSuggestedQuery(response.data.query);
            }
            message.success("Images fetched successfully!");
        } catch (error) {
            console.error('Error during the API call:', error);
            message.error("Failed to fetch images. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    const handleDownloadZip = async () => {
        const zip = new JSZip();
        imageUrls.forEach((image, index) => {
            const imgData = image.data.replace(/^data:image\/(png|jpeg|jpg);base64,/, '');
            zip.file(image.name, imgData, { base64: true });
        });

        const content = await zip.generateAsync({ type: 'blob' });
        const folderName = tempSettings.folderName || 'images';
        saveAs(content);
    };

    const showModal = () => {
        setTempSettings({
            selectedIndex: selectedIndex,
            url: url,
            k: k,
            folderName: tempSettings.folderName,
            selectedDevice: selectedDevice,
            savedUrls: tempSettings.savedUrls,
            threshold: threshold
        });
        setModalVisible(true);
    };

    const handleModalCancel = () => {
        setTempSettings({
            selectedIndex: selectedIndex,
            url: url,
            k: k,
            folderName: tempSettings.folderName,
            selectedDevice: selectedDevice,
            savedUrls: tempSettings.savedUrls,
            threshold: threshold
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

    const handleSuggestedQueryClick = (suggestedQuery: string) => {
        setQuery(suggestedQuery);
        handleSearch(suggestedQuery);
        setSuggestedQuery(null);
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
                width={400}
            >
                <p style={{ fontSize: '18px' }}>Follow these steps to use the image search feature:</p>
                <ol style={{ fontSize: '16px' }}>
                    <li>Fill the configs from settings button</li>
                    <li>Type the query</li>
                    <li>Click "Search" to fetch images based on your query.</li>
                    <li>View or download the images as needed.</li>
                </ol>
            </Drawer>

            <div
                style={{
                    display: 'flex',
                    justifyContent: 'center',
                    alignItems: 'center',
                    flexGrow: 1,
                    padding: '16px',
                }}
            >
                <div style={{ textAlign: 'center' }}>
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
                                onClick={() => {handleSearch(query)}}
                                disabled={!query || !selectedIndex || !url}
                                style={{ width: '150px' }}
                            >
                                {loading ? <Spin /> : 'Search'}
                            </Button>
                        </Tooltip>
                    </div>

                    {suggestedQuery && (
                        <div style={{ textAlign: 'center', marginTop: '10px' }}>
                            <p>Did you mean <Button type="link" onClick={() => handleSuggestedQueryClick(suggestedQuery)}>{suggestedQuery}</Button>?</p>
                        </div>
                    )}

                    {loading && (
                        <div style={{ marginTop: '16px' }}>
                            <Spin tip="Fetching images..." />
                        </div>
                    )}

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
                                            .slice(0, k ?? 1)
                                            .map((image, index) => (
                                                <img
                                                    key={index}
                                                    src={image.data}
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
                onClose={handleModalCancel}
                width={400}
            >
                {/* Select Index Section */}
                <div style={{ border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px', position: 'relative' }}>
                    <Tooltip title="Select the indexing type for your search.">
                        <InfoCircleOutlined
                            style={{
                                position: 'absolute',
                                top: '10px',
                                right: '10px',
                                cursor: 'pointer',
                                color: '#1890ff',
                                fontSize: '16px'
                            }}
                        />
                    </Tooltip>
                    <h3>Select Index</h3>
                    <Radio.Group onChange={handleIndexChange} value={tempSettings.selectedIndex}>
                        <Radio value="IndexIVFPQ">IndexIVFPQ</Radio>
                        <Radio value="IndexFlatL2">IndexFlatL2</Radio>
                        <Radio value="IndexIVFFlat">IndexIVFFlat</Radio>
                    </Radio.Group>
                </div>

                {/* Number of Images to Display Section */}
                <div style={{ border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px', position: 'relative' }}>
                    <Tooltip title="This is the number of images that will be displayed on the screen.">
                        <InfoCircleOutlined
                            style={{
                                position: 'absolute',
                                top: '10px',
                                right: '10px',
                                cursor: 'pointer',
                                color: '#1890ff',
                                fontSize: '16px'
                            }}
                        />
                    </Tooltip>
                    <h3>Number of Images to Display</h3>
                    <InputNumber
                        min={1}
                        value={tempSettings.k}
                        onChange={(value) => setTempSettings(prev => ({ ...prev, k: value }))}
                        style={{ width: '100%' }}
                    />
                </div>

                {/* URL Selection Section */}
                <div style={{ border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px', position: 'relative' }}>
                    <Tooltip title="Enter the URL of the folder that contains image to find similarities.">
                        <InfoCircleOutlined
                            style={{
                                position: 'absolute',
                                top: '10px',
                                right: '10px',
                                cursor: 'pointer',
                                color: '#1890ff',
                                fontSize: '16px'
                            }}
                        />
                    </Tooltip>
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

                {/* Threshold Section */}
                <div style={{ border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px', position: 'relative' }}>
                    <Tooltip title="Set the similarity threshold for image matching.">
                        <InfoCircleOutlined
                            style={{
                                position: 'absolute',
                                top: '10px',
                                right: '10px',
                                cursor: 'pointer',
                                color: '#1890ff',
                                fontSize: '16px'
                            }}
                        />
                    </Tooltip>
                    <h3>Threshold: <span style={{ fontWeight: 'normal' }}>{tempSettings.threshold}</span></h3>
                    <Slider
                        min={-1}
                        max={1}
                        step={0.01}
                        value={typeof tempSettings.threshold === 'number' ? tempSettings.threshold : 0}
                        onChange={(value) => setTempSettings((prev) => ({ ...prev, threshold: value }))}
                        style={{ width: '100%' }}
                    />
                </div>

                {/* Select Device Section */}
                <div style={{ border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px', position: 'relative' }}>
                    <Tooltip title="Choose between CPU or GPU for processing.">
                        <InfoCircleOutlined
                            style={{
                                position: 'absolute',
                                top: '10px',
                                right: '10px',
                                cursor: 'pointer',
                                color: '#1890ff',
                                fontSize: '16px'
                            }}
                        />
                    </Tooltip>
                    <h3>Select Device</h3>
                    <Radio.Group
                        onChange={(e) => setTempSettings(prev => ({ ...prev, selectedDevice: e.target.value }))}
                        value={tempSettings.selectedDevice}
                    >
                        <Radio value="cpu">CPU</Radio>
                        <Radio value="gpu">GPU</Radio>
                    </Radio.Group>
                </div>

                {/* Download Folder Name Section */}
                <div style={{ border: '1px solid #ccc', padding: '10px', borderRadius: '8px', marginBottom: '16px', position: 'relative' }}>
                    <Tooltip title="Enter the name of the folder you will download.">
                        <InfoCircleOutlined
                            style={{
                                position: 'absolute',
                                top: '10px',
                                right: '10px',
                                cursor: 'pointer',
                                color: '#1890ff',
                                fontSize: '16px'
                            }}
                        />
                    </Tooltip>
                    <h3>Download Folder Name</h3>
                    <Input
                        placeholder="Enter folder name"
                        value={tempSettings.folderName}
                        onChange={handleFolderNameChange}
                        style={{ width: '100%' }}
                    />
                </div>

                {/* Save Settings Button */}
                <div style={{ marginTop: '20px' }}>
                    <Button type="primary" onClick={handleSaveSettings}>
                        Save Settings
                    </Button>
                </div>
            </Drawer>
        </div>
    );
}

export default App;
