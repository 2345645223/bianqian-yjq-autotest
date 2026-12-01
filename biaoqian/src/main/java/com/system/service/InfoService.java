package com.system.service;

import com.github.pagehelper.PageHelper;
import com.github.pagehelper.PageInfo;
import com.system.entity.Info;
import com.system.entity.InfoTag;
import com.system.entity.Tag;
import com.system.mapper.FavoriteMapper;
import com.system.mapper.InfoMapper;
import com.system.mapper.InfoTagMapper;
import com.system.mapper.TagMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
public class InfoService {
    
    @Autowired
    private InfoMapper infoMapper;
    
    @Autowired
    private InfoTagMapper infoTagMapper;
    
    @Autowired
    private TagMapper tagMapper;
    
    @Autowired
    private FavoriteMapper favoriteMapper;
    
    public PageInfo<Info> findAll(Integer pageNum, Integer pageSize, Long categoryId, Long tagId, String keyword, Long userId) {
        PageHelper.startPage(pageNum, pageSize);
        List<Info> list = infoMapper.findAll(categoryId, tagId, keyword);
        for (Info info : list) {
            info.setTags(tagMapper.findByInfoId(info.getId()));
            if (userId != null) {
                info.setIsFavorite(favoriteMapper.findByUserIdAndInfoId(userId, info.getId()) != null);
            }
        }
        return new PageInfo<>(list);
    }
    
    public Info findById(Long id, Long userId) {
        Info info = infoMapper.findById(id);
        if (info != null) {
            info.setTags(tagMapper.findByInfoId(info.getId()));
            if (userId != null) {
                info.setIsFavorite(favoriteMapper.findByUserIdAndInfoId(userId, info.getId()) != null);
            }
            infoMapper.incrementViewCount(id);
        }
        return info;
    }
    
    public PageInfo<Info> findFavorites(Integer pageNum, Integer pageSize, Long userId) {
        PageHelper.startPage(pageNum, pageSize);
        List<Info> list = infoMapper.findFavoritesByUserId(userId);
        for (Info info : list) {
            info.setTags(tagMapper.findByInfoId(info.getId()));
            info.setIsFavorite(true);
        }
        return new PageInfo<>(list);
    }
    
    @Transactional
    public boolean save(Info info, Long[] tagIds) {
        int result;
        if (info.getId() == null) {
            result = infoMapper.insert(info);
        } else {
            result = infoMapper.update(info);
            infoTagMapper.deleteByInfoId(info.getId());
        }
        
        if (result > 0 && tagIds != null && tagIds.length > 0) {
            for (Long tagId : tagIds) {
                InfoTag infoTag = new InfoTag();
                infoTag.setInfoId(info.getId());
                infoTag.setTagId(tagId);
                infoTagMapper.insert(infoTag);
            }
        }
        return result > 0;
    }
    
    @Transactional
    public boolean delete(Long id) {
        infoTagMapper.deleteByInfoId(id);
        return infoMapper.deleteById(id) > 0;
    }
}

